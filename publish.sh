#!/bin/bash
# Saves changes, pushes to GitHub, and turns on GitHub Pages the first time. Run it after every update.
set -e
cd "$(dirname "$0")"
command -v gh >/dev/null || { echo "Install the GitHub CLI first:  brew install gh"; exit 1; }
gh auth status >/dev/null 2>&1 || gh auth login --web --git-protocol https
gh auth setup-git
U=$(gh api user -q .login)
git add -A
git diff --cached --quiet || git commit -qm "Update plan"
if gh repo view "$U/austin-trip" >/dev/null 2>&1; then
  git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$U/austin-trip.git"
  git push -u origin main
else
  gh repo create austin-trip --public --source=. --remote=origin --push
fi
gh api "repos/$U/austin-trip/pages" >/dev/null 2>&1 ||
  gh api -X POST "repos/$U/austin-trip/pages" -f 'source[branch]=main' -f 'source[path]=/docs' >/dev/null
URL="https://$U.github.io/austin-trip/"
printf "Publishing"
for i in $(seq 40); do curl -sfo /dev/null "$URL" && break; printf "."; sleep 5; done
echo; echo "Live: $URL"; echo "Your list: $URL#lucas"
command -v open >/dev/null && open "$URL#lucas"
