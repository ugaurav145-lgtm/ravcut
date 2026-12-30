import uuid
import redis
from .config import REDIS_URL

client = redis.Redis.from_url(REDIS_URL)
LIMIT, WINDOW_MS = 10, 100_000

SCRIPT = client.register_script("""
local t = redis.call('TIME')
local now = t[1] * 1000 + math.floor(t[2] / 1000)
local window = tonumber(ARGV[2])
redis.call('ZREMRANGEBYSCORE', KEYS[1], 0, now - window)
if redis.call('ZCARD', KEYS[1]) < tonumber(ARGV[3]) then
  redis.call('ZADD', KEYS[1], now, ARGV[1])
  redis.call('PEXPIRE', KEYS[1], window)
  return 0
end
local first = redis.call('ZRANGE', KEYS[1], 0, 0, 'WITHSCORES')
return tonumber(first[2]) + window - now
""")


def wait_seconds(user_id: str) -> int:
    ms = SCRIPT(keys=[f"rate:{user_id}"], args=[str(uuid.uuid4()), WINDOW_MS, LIMIT])
    return (int(ms) + 999) // 1000
