import json
import warnings
import logging

_logger = logging.getLogger(__name__)

class ModelSID:
    """
    Base class for loading and indexing YANG model SID files.

    Holds the SID mapping tables required for CORECONF conversion.

    Attributes:
        sid_files: List of paths to .sid files.
        sids: Mapping of YANG identifier to SID value.
        types: Mapping of YANG identifier to data type.
        ids: Inverse mapping of SID value to identifier.
        key_mapping: Mapping of list SIDs to their key component SIDs.

    Example:
        - model = ModelSID(["module-1.sid", "module-2.sid"])
    """

    SID_EXT_MODULE = "ietf-sid-file-extension"
    EXT_FLAG = f"{SID_EXT_MODULE}:sid-extensions"
    EXT_TYPE = f"{SID_EXT_MODULE}:type"
    EXT_KEYS = f"{SID_EXT_MODULE}:keys"

    def __init__(self, sid_files: list[str]):
        self.sid_files = sid_files # .sid file paths
        self.sids, self.types, self.key_mapping, self.namespace = self._collect_sid_data() #req. ltn22/pyang
        self.ids = {v: k for k, v in self.sids.items()} # {sid:id}

    def _parse_sid_file(self, sid_filename: str) -> tuple:
        """
        Parse a single SID file.

        Supported formats:
            - Current: "item" list, with types and list keys stored in each
              item ("ietf-sid-file-extension:type" / "ietf-sid-file-extension:keys").
            - Legacy: "item" (or "items") list with a plain "type" field per item,
              and list keys in a top-level "key-mapping" object.

        Args:
            sid_filename: Path to the .sid file.

        Returns:
            Tuple of (module_name: str, items: list, legacy_key_mapping: dict).

        Raises:
            FileNotFoundError: If the SID file does not exist.
            JSONDecodeError: If the file is not valid JSON.
        """

        with open(sid_filename, "r") as f:
            obj = json.load(f)

        is_standard = len(obj) == 1 and list(obj.keys())[0].endswith("sid-file")
        sid_data = list(obj.values())[0] if is_standard else obj  # RFC‑9595 standard container

        items = sid_data.get("item") or sid_data.get("items", [])
        module_name = sid_data.get("module-name", "unknown")
        legacy_key_mapping = sid_data.get("key-mapping", {}) # DEPRECATED

        # Warn about outdated formats
        ext_flag = sid_data.get(self.EXT_FLAG)
        is_legacy_extended = ext_flag is None and "key-mapping" in sid_data

        if not is_standard:
            warnings.warn(
                f"Legacy or non-standard SID file detected ({sid_filename}). "
                "Regenerate it using the latest ltn22/pyang with the --sid-extension option.",
                stacklevel=2
            )
        elif is_legacy_extended:
            warnings.warn(
                f"{sid_filename} uses a legacy SID extensions format. "
                "Regenerate it using the latest ltn22/pyang with the --sid-extension option.",
                stacklevel=2
            )
        elif not ext_flag:
            warnings.warn(
                f"{sid_filename} does not contain SID extensions. "
                "Regenerate it using the latest ltn22/pyang with the --sid-extension option.",
                stacklevel=2
            )

        return module_name, items, legacy_key_mapping

    @staticmethod
    def _parse_ext_type(ext_type: list):
        """
        Convert an "ietf-sid-file-extension:type" value into the internal
        type representation used by the model:
            - "uint8"                                         for a plain type
            - {"type": "enumeration", "values": {0: "name"}}  for an enumeration
            - {"type": "bits", "values": {0: "name"}}         for bits (position: name)
            - [type, type, ...]                               for a union (one entry per member type)
        """

        def convert(t):
            if t["base-type"] == "enumeration":
                values = {e["enum-value"]: e["enum-name"] for e in t["enumerate"]}
                return {"type": "enumeration", "values": values}
            if t["base-type"] == "bits":
                values = {b["bit-position"]: b["bit-name"] for b in t["bits"]}
                return {"type": "bits", "values": values}
            return t["base-type"]

        types = [convert(t) for t in ext_type]
        return types[0] if len(types) == 1 else types

    @staticmethod
    def _parse_legacy_type(legacy_type):
        """
        Convert a legacy plain "type" value into the internal type representation
        (see _parse_ext_type). The legacy format stored:
            - "uint8"                 for a plain type (bits included, without names)
            - {"0": "name", ...}      for an enumeration
            - [type, type, ...]       for a union
        """

        if isinstance(legacy_type, dict): # enumeration
            values = {int(k): v for k, v in legacy_type.items()}
            return {"type": "enumeration", "values": values}
        if isinstance(legacy_type, list): # union
            return [ModelSID._parse_legacy_type(t) for t in legacy_type]
        if legacy_type == "bits": # bit names are not available in the legacy format
            return {"type": "bits", "values": {}}
        return legacy_type

    def _collect_sid_data(self) -> tuple:
        """
        Aggregate SID mappings from all loaded SID files.

        Builds the following tables:
            - sids: {identifier: sid_value} for all data nodes
            - types: {identifier: yang_type} for typed nodes
            - key_mapping: {list_sid: [key_sid, ...]} for list key resolution
            - namespace: {identifier: namespace}

        Returns:
            Tuple of (sids: dict, types: dict, key_mapping: dict, namespace: dict).
        """

        # Initialize mapping tables
        sids = {}
        types = {}
        key_mapping = {}
        namespace = {}

        for sid_filename in self.sid_files:

            # Read the contents of the sid files
            _logger.debug("Loading SID file: %s", sid_filename)
            module_name, items, legacy_km = self._parse_sid_file(sid_filename)

            key_mapping.update(legacy_km)

            for item in items:
                identifier = item["identifier"]
                sid = int(item["sid"])

                # Save the SIDs
                if item["namespace"] == "identity": # save as module-name:identity
                    sids[f"{module_name}:{identifier}"] = sid
                else:
                    sids[identifier] = sid

                # Save the leaf type
                if self.EXT_TYPE in item:
                    types[identifier] = self._parse_ext_type(item[self.EXT_TYPE])
                elif "type" in item: # legacy
                    types[identifier] = self._parse_legacy_type(item["type"])

                # Save the list keys
                if self.EXT_KEYS in item:
                    key_mapping[str(sid)] = [int(k) for k in item[self.EXT_KEYS]]

                # Save the namespace
                namespace[identifier] = item["namespace"]

            # Save module name & ranges = {'module-name': [(start, end)], ...} ?
            # ranges[obj["module-name"]] = _parse_assignment_ranges(obj)

            _logger.debug(
                "Parsed SID module '%s': items=%d, typed-leaves=%d, key-mappings=%d",
                module_name, len(items), len(types), len(key_mapping)
            )

        _logger.info(
            "Collected SID data: %d module(s), %d sids, %d typed leaves, %d key mappings",
            len(self.sid_files), len(sids), len(types), len(key_mapping)
        )

        return sids, types, key_mapping, namespace
