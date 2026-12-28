# the built program starts, shows its window and answers the command line
set -e
./dist/SIDownloader &
app=$!
trap 'kill $app 2>/dev/null; pkill -f dist/SIDownloader 2>/dev/null || true' EXIT
for i in $(seq 1 60); do
  sleep 2
  if ./dist/si-cli add "http://127.0.0.1:9/unix.zip" --later && ./dist/si-cli list | grep -q unix.zip; then
    echo "app ok"
    exit 0
  fi
done
exit 1
