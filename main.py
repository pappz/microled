import mynetwork


def deep_sleep():
    print("bye")
    from powermgm import deep_sleep
    deep_sleep()


def ota_check():
    import otapromoter
    try:
        from machine import reset
    except:
        from moc.machine import reset
    try:
        promoter = otapromoter.OTAPromoter('http://192.168.0.10:9090')
        if promoter.check_and_update():
            reset()
    except otapromoter.OTAException as e:
        print(e)
        return
    except OSError as e:
        print(e)
        return


def on_hard_reset():
    try:
        import utime as time
    except:
        import time

    try:
        print('powered on or hard reset, wait {} sec before start'.format(3, 'sec before start'))
        time.sleep(3)  # wait to firmware update
    except KeyboardInterrupt:
        print("key interrupt")
        import sys
        sys.exit()

    if not connect_network():
        print("failed to connect to net")
        return

    ota_check()


def connect_network():
    try:
        mynetwork.connect_and_wait()
    except mynetwork.WifiError as e:
        print(str(e))
    return mynetwork.is_connected()


def reset():
    try:
        from machine import reset
    except:
        from moc.machine import reset
    reset()


def gc():
    import gc
    gc.collect()


def main():
    import powermgm
    if not powermgm.is_woke_from_deep_sleep():
        import blinker
        blinker.on()
        on_hard_reset()

    import app
    app.on_wake_up()
    connect_network()
    try:
        app.run()
    except Exception as e:
        print("app failed: %r" % e)
    reset()


if __name__ == '__main__':
    main()
