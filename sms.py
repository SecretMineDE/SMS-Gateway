import utils
import tplinkrouterc6u

log = utils.get_logger("sms")

def send_sms(receiver_number, text):
    config = utils.get_config()["mr100"]
    router = tplinkrouterc6u.TplinkRouterProvider.get_client(config["host"], config["password"])
    router.authorize()
    log.debug(f"Sending SMS to {receiver_number}: {text}")
    router.send_sms(receiver_number, text)
