import mqtt
import json
import led
import uasyncio as asyncio

_POLL_INTERVAL_MS = 200
_REFRESH_INTERVAL = 2

_led = led.Led()
task = None


def on_wake_up():
    _led.run_effect()


def run():
    mqtt.set_callback(on_command)
    asyncio.run(main_loop())


async def main_loop():
    asyncio.create_task(refresh_loop())
    await mqtt.connect()
    while True:
        await mqtt.poll()
        await asyncio.sleep_ms(_POLL_INTERVAL_MS)


async def refresh_loop():
    while True:
        await asyncio.sleep(_REFRESH_INTERVAL)
        _led.refresh()


def on_command(topic, msg):
    print('new msg', topic, msg)
    try:
        jmsg = json.loads(msg)
        action = jmsg["action"]
        global task

        if action == "off":
            print('cmd: off')
            _cancel_task()
            task = asyncio.create_task(_led.fade(0, 0, 0))
        elif action == "demo":
            print('cmd: demo')
            _cancel_task()
            task = asyncio.create_task(_led.demo())
        elif action == "reboot":
            print('cmd: reboot')
            import machine
            _cancel_task()
            _led.fade_out()
            machine.reset()

    except Exception as e:
        print(str(e))
        return


def _cancel_task():
    global task
    if task:
        task.cancel()
        task = None
