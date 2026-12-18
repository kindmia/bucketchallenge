# import
from modulino import ModulinoDistance
from machine import I2C
from micropython_utilities import ESPNowManager
from time import sleep_ms, ticks_ms, ticks_diff
 
# I2C starten
i2c = I2C(1)
 
print("Suche Distance-Sensor...")
print("Gefundene I2C-Geraete:", i2c.scan())
 
# distanzsensor
sensor = ModulinoDistance(i2c)
 
# esp-now sender
manager = ESPNowManager()
my_mac = manager.start()
 
print("ESP-NOW gestartet")
print("Meine MAC-Adresse:", my_mac)
 
# Einstellungen
DISTANZ_GRENZE = 10
COOLDOWN = 10000
 
# Ball Status
ball_vorher = False
letzter_punkt = None
 
# Ball Erkennen
def ball_im_eimer():
    distance = sensor.distance
    print("Distanz:", distance, "cm")

    if distance < DISTANZ_GRENZE:
        return True
    
    return False
 
# Punkt Senden
def punkt_senden():
    manager.send_broadcast("POINT")
    print("Punkt ueber ESP-NOW gesendet!")
 
# Hauptschleife
while True:
    ball_aktuell = ball_im_eimer()
    jetzt = ticks_ms()
    cooldown_vorbei = (
        letzter_punkt is None
        or ticks_diff(jetzt, letzter_punkt) >= COOLDOWN
    )
 
    if ball_aktuell and not ball_vorher and cooldown_vorbei:
        print("BALL ERKANNT!")
        punkt_senden()
        letzter_punkt = jetzt

    ball_vorher = ball_aktuell
    sleep_ms(500)