#!/bin/bash

# Re-generate samples' SID files in one go.
# Uses gen_sid.sh

script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" &>/dev/null && pwd -P)

echo "Regenerating samples' SID files..."

cd $script_dir
cd ../samples

# ---------------------------------------------------------
cd basic
bash $script_dir/gen_sid.sh example-1.yang 60000 10 &>/dev/null
cd ..

# ---------------------------------------------------------
cd datastore
bash $script_dir/gen_sid.sh coreconf-m2m@2026-03-29.yang 100000 400 &>/dev/null
bash $script_dir/gen_sid.sh ietf-schc@2026-02-24.yang 2550 400 &>/dev/null
cd ..

# ---------------------------------------------------------
cd libconf
bash $script_dir/gen_sid.sh example-2.yang 60000 20 &>/dev/null
cd ..

# ---------------------------------------------------------
cd multisid
bash ash $script_dir/gen_sid.sh ietf-schc@2023-01-28.yang 60000 500 &>/dev/null
bash ash $script_dir/gen_sid.sh ietf-schc-oam@2021-11-10.yang 2000000 300 &>/dev/null
cd ..

# ---------------------------------------------------------
cd validation
bash $script_dir/gen_sid.sh example-4-a.yang 60000 10 &>/dev/null
cd ..

echo "Done."
