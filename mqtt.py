from umqtt.simple import MQTTClient
import config
import uasyncio as asyncio
import utime

_KEEPALIVE = 60
_PING_INTERVAL_MS = 20000
_RETRY_DELAY = 2

_c = MQTTClient("led", config.mqtt_address, 1883, config.mqtt_user, config.mqtt_pwd, _KEEPALIVE)
_topic = "kesmarki/light/flower"
_last_ping = 0


def set_callback(cb):
    _c.set_callback(cb)


async def connect():
    global _last_ping
    while True:
        _close()
        try:
            print("try to connect")
            _c.connect(True)
            _c.subscribe(_topic)
            _last_ping = utime.ticks_ms()
            return
        except Exception as e:
            print("mqtt: %r" % e)
        await asyncio.sleep(_RETRY_DELAY)


async def poll():
    global _last_ping
    try:
        _c.check_msg()
        if utime.ticks_diff(utime.ticks_ms(), _last_ping) >= _PING_INTERVAL_MS:
            _c.ping()
            _last_ping = utime.ticks_ms()
        return
    except Exception as e:
        print("mqtt: %r" % e)
    await connect()


def _close():
    try:
        _c.sock.close()
    except Exception:
        pass
