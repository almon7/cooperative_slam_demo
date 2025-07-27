# The following aliases are provided for project level convenience
# To load these aliases, run the following command:
# source .aliases
alias build='docker compose up --build'
alias down='docker compose down'
alias up='docker compose up'
alias app-bash='docker compose exec app bash'
alias format='docker compose exec app /bin/bash /workspace/src/scripts/format.sh'
alias code-checks='docker compose exec app /bin/bash /workspace/src/scripts/code-checks.sh'
alias run-tests='docker compose exec app /bin/bash /workspace/src/scripts/run-tests.sh'