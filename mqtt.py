from paho.mqtt import client as mqtt_client
import utils
import time
import json
import sms


log = utils.get_logger("mqtt")


def connect_mqtt():
    def on_connect(client, userdata, flags, rc, properties):
        if rc == 0:
            print("Connected to MQTT Broker!")
            subscribe(client)
        else:
            print("Failed to connect, return code %d\n", rc)

    config = utils.get_config()
    mqtt_config = config["mqtt"]
    client = mqtt_client.Client(client_id=mqtt_config["client_id"], callback_api_version=mqtt_client.CallbackAPIVersion.VERSION2)

    client.username_pw_set(mqtt_config["user"], mqtt_config["password"])
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.connect(mqtt_config["host"], mqtt_config["port"])
    return client

FIRST_RECONNECT_DELAY = 1
RECONNECT_RATE = 2
MAX_RECONNECT_COUNT = 20
MAX_RECONNECT_DELAY = 60

def on_disconnect(client, userdata, flags, rc, properties):
    log.info("Disconnected with result code: %s", rc)
    reconnect_count, reconnect_delay = 0, FIRST_RECONNECT_DELAY
    while reconnect_count < MAX_RECONNECT_COUNT:
        log.info("Reconnecting in %d seconds...", reconnect_delay)
        time.sleep(reconnect_delay)

        try:
            client.reconnect()
            log.info("Reconnected successfully!")
            return
        except Exception as err:
            log.error("%s. Reconnect failed. Retrying...", err)

        reconnect_delay *= RECONNECT_RATE
        reconnect_delay = min(reconnect_delay, MAX_RECONNECT_DELAY)
        reconnect_count += 1
    log.info("Reconnect failed after %s attempts. Exiting...", reconnect_count)


def subscribe(client: mqtt_client):
    def on_message(client, userdata, msg):
        log.debug(f"Received `{msg.payload.decode()}` from `{msg.topic}` topic")
        receivers = config["sms"]["receiver_map"]
        if msg.topic not in receivers.keys():
            log.warn(f"Receiver not in valid receivers")
            return
        receiver_number = receivers[msg.topic]
        sms.send_sms(receiver_number, msg.payload.decode())

      
    config = utils.get_config()
    mqtt_config = config["mqtt"]
    sms_config = config["sms"]
    topics = sms_config["receiver_map"].keys()
    for t in topics:
        client.subscribe(t)
        log.debug(f"Subscribed to {t}")
    client.on_message = on_message
    


def start_listener():
    client = connect_mqtt()
    client.loop_forever()

if __name__ == '__main__':
    start_listener()
