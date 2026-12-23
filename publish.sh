#!/usr/bin/env bash
# Publishes the profile. Needs git and the GitHub CLI, signed in as BacemGarrouch (gh auth login).
#   ./publish.sh            create the profile repository and push it
#   ./publish.sh details    set descriptions and topics on your own three repositories
set -euo pipefail
cd "$(dirname "$0")"
me=BacemGarrouch
[ "$(gh api user -q .login)" = "$me" ] || { echo "gh is not signed in as $me"; exit 1; }

if [ "${1:-}" = details ]; then
  gh repo edit $me/LivingMapCommandras- \
    --description "Rescue robots that finish a mission from beacons left by a lost scout. Command post, radio mesh and simulator." \
    --add-topic robotics,ros2,search-and-rescue,mesh-network,simulation,path-planning
  gh repo edit $me/derja-discord-bot \
    --description "Discord bot that translates Tunisian Arabic, glossary first and language model second." \
    --add-topic discord-bot,tunisian-arabic,arabizi,translation,nlp
  gh repo edit $me/CGI-ENIT \
    --description "Member space for ENIT's industrial engineering club: events, waiting lists, live project boards." \
    --add-topic nextjs,supabase,typescript,industrial-engineering,enit
  exit
fi

if gh repo view $me/$me >/dev/null 2>&1; then
  echo "$me/$me already exists. Nothing was changed; merge the files by hand."; exit 1
fi
cd BacemGarrouch
[ -d .git ] || git init -q -b main
git add -A
git commit -qm "Profile: when have you seen enough to act?"
gh repo create $me/$me --public --source . --push
gh workflow run daily.yml || echo "Start the first run from the Actions tab."
echo "Live at https://github.com/$me"
