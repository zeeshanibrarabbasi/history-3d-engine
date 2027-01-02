cd /home/claude/geo; python3 film/build.py && timeout 560 python3 film/st.py "$@" 2>&1 | cut -c1-1200 | grep -v -E "proxy|accounts.google|If a host|Allowed dom|Use the Read" | head -14
