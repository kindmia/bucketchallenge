# import
import random
import math

from lcd_i2c import LCD
from machine import I2C, Pin, PWM
from time import sleep_ms, ticks_ms, ticks_diff
from modulino import ModulinoPixels, ModulinoBuzzer, ModulinoButtons
from espnow_manager import ESPNowManager

# module initialisieren
lcd = LCD(0x27, 16, 2, i2c=I2C(1))
lcd.begin()

pixels = ModulinoPixels()
buzzer = ModulinoBuzzer()
buttons = ModulinoButtons()

# esp-now
manager = ESPNowManager()
my_mac = manager.start()

print("ESP-NOW gestartet")
print("Meine MAC-Adresse:", my_mac)

# dual button
button_blau = Pin("A1", Pin.IN, Pin.PULL_UP)
button_rot = Pin("A0", Pin.IN, Pin.PULL_UP)

# servo initialisieren
servo = PWM(Pin("A2"), freq=50)

SERVO_MIN = 500
SERVO_MAX = 800

SERVO_MITTE = (SERVO_MIN + SERVO_MAX) // 2

# schnellere bewegung:
# eine komplette fahrt dauert 1,2 sekunden.
SERVO_STRECKE_MS = 1200

# servo wird alle 20 ms aktualisiert.
SERVO_UPDATE_MS = 20

servo_position = SERVO_MITTE
servo_ziel = SERVO_MITTE
servo_richtung = 1

servo_letzte_bewegung = ticks_ms()
servo_pause_bis = ticks_ms()
servo_level = 1

# zeitbasierte bewegung fuer level 4 bis 6
servo_start_position = SERVO_MITTE
servo_bewegung_start = ticks_ms()
servo_bewegung_dauer = SERVO_STRECKE_MS

# spielvariabel
modus = 0

spieler1_punkte = 0
spieler2_punkte = 0

aktueller_spieler = 1

reset_bestaetigen = False
spiel_beendet = False

meldung_bis = None

# button-zustaende
a_vorher = False
b_vorher = False
c_vorher = False

rot_vorher = False
blau_vorher = False

# leds
# eine funktion fuer alle led-farben vermeidet wiederholte schleifen.
def leds_setzen(farbe):
    for i in range(8):
        if farbe is None:
            if i < 4:
                pixels.set_rgb(i, 255, 0, 0, 50)
            else:
                pixels.set_rgb(i, 0, 0, 255, 50)
        else:
            pixels.set_rgb(i, farbe[0], farbe[1], farbe[2], 50)
    pixels.show()

def leds_weiss():
    leds_setzen((255, 255, 255))

def leds_rot():
    leds_setzen((255, 0, 0))

def leds_blau():
    leds_setzen((0, 0, 255))

def leds_rot_blau():
    leds_setzen(None)

# buzzer
def punkt_ton():
    buzzer.tone(
        ModulinoBuzzer.NOTES["C5"],
        250,
        blocking=False
    )

# servo position einstellen
def servo_winkel(wert):
    wert = max(0, min(1023, wert))

    # 0-1023 auf servo-impulse von 1-2 ms abbilden
    impuls_us = 1000 + (wert * 1000 // 1023)

    # 50 hz = 20.000 mikrosekunden pro periode
    duty = int(impuls_us * 65535 // 20000)
    servo.duty_u16(duty)

# servo level bestimmen
def servo_level_pruefen():
    global servo_level
    global servo_ziel
    global servo_position
    global servo_richtung
    global servo_pause_bis
    global servo_start_position
    global servo_bewegung_start
    global servo_bewegung_dauer
    global servo_letzte_bewegung

    if modus == 0 or spiel_beendet:
        neues_level = 1
    elif aktueller_spieler == 1:
        neues_level = spieler1_punkte + 1
    else:
        neues_level = spieler2_punkte + 1
    neues_level = min(neues_level, 9)
    if neues_level != servo_level:
        altes_level = servo_level
        servo_level = neues_level
        print("Servo Level:", servo_level)

        # level 1-3
        if servo_level <= 3:
            servo_ziel = SERVO_MITTE
            servo_position = SERVO_MITTE
            servo_richtung = 1
            servo_start_position = SERVO_MITTE
            servo_bewegung_start = ticks_ms()
            servo_bewegung_dauer = SERVO_STRECKE_MS
            servo_winkel(SERVO_MITTE)

        # level 4-6
        elif servo_level <= 6:
            # bewegung nur beim eintritt in level 4 starten.
            if altes_level <= 3 or altes_level > 6:
                servo_richtung = 1
                servo_ziel = SERVO_MAX
                servo_start_position = servo_position
                servo_bewegung_start = ticks_ms()
                strecke = abs(
                    servo_ziel - servo_start_position
                )
                gesamtstrecke = SERVO_MAX - SERVO_MIN
                servo_bewegung_dauer = max(
                    1,
                    SERVO_STRECKE_MS * strecke // gesamtstrecke
                )

        # level 7-9
        else:
            servo_ziel = random.randint(
                SERVO_MIN,
                SERVO_MAX
            )
            servo_pause_bis = ticks_ms()
            servo_letzte_bewegung = ticks_ms()

# servo bewegen
def servo_bewegen():
    global servo_position
    global servo_ziel
    global servo_richtung
    global servo_letzte_bewegung
    global servo_pause_bis
    global servo_start_position
    global servo_bewegung_start
    global servo_bewegung_dauer
    jetzt = ticks_ms()

    # level 1-3
    # servo bleibt in der mitte.
    if servo_level <= 3:
        if servo_position != SERVO_MITTE:
            servo_position = SERVO_MITTE
            servo_winkel(SERVO_MITTE)

        return

    # level 4-6
    # schnelle und flüssige bewegung.

    if servo_level <= 6:
        if ticks_diff(
            jetzt,
            servo_letzte_bewegung
        ) < SERVO_UPDATE_MS:
            return

        servo_letzte_bewegung = jetzt

        vergangen = ticks_diff(
            jetzt,
            servo_bewegung_start
        )

        if servo_bewegung_dauer <= 0:
            fortschritt = 1.0
        else:
            fortschritt = (
                vergangen / servo_bewegung_dauer
            )

        if fortschritt >= 1.0:
            fortschritt = 1.0

        # weiche beschleunigung

        weich = (
            1 - math.cos(fortschritt * math.pi)
        ) / 2

        differenz = (
            servo_ziel - servo_start_position
        )

        neue_position = (
            servo_start_position + differenz * weich
        )

        servo_position = int(neue_position)

        # ziel erreicht

        if fortschritt >= 1.0:
            servo_position = servo_ziel

            # bewegungsrichtung umdrehen
            servo_richtung = -servo_richtung

            if servo_richtung == 1:
                servo_ziel = SERVO_MAX
            else:
                servo_ziel = SERVO_MIN

            servo_start_position = servo_position
            servo_bewegung_start = jetzt

            servo_bewegung_dauer = SERVO_STRECKE_MS

        servo_winkel(servo_position)

        return

    # level 7-9
    # schnelle zufällige bewegung.
    if ticks_diff(jetzt, servo_pause_bis) < 0:
        return

    if ticks_diff(
        jetzt,
        servo_letzte_bewegung
    ) >= SERVO_UPDATE_MS:
        servo_letzte_bewegung = jetzt

        # schnellere bewegung in richtung ziel
        if servo_position < servo_ziel:
            servo_position = min(
                servo_position + 4,
                servo_ziel
            )
        elif servo_position > servo_ziel:
            servo_position = max(
                servo_position - 4,
                servo_ziel
            )
        else:
            # kürzere zufällige pause
            servo_pause_bis = (
                ticks_ms() + random.randint(250, 900)
            ) 
            # neues zufälliges ziel
            servo_ziel = random.randint(
                SERVO_MIN,
                SERVO_MAX
            )

        servo_winkel(servo_position)

# hauptmenü
def hauptmenue():
    lcd.clear()
    lcd.print("Waehle einen")
    lcd.set_cursor(0, 1)
    lcd.print("Spielmodus")

    leds_weiss()

# punkte anzeigen
def punkte_anzeigen():
    lcd.clear()

    if aktueller_spieler == 1:
        lcd.print("Spieler 01: ")
        lcd.print(str(spieler1_punkte))
    else:
        lcd.print("Spieler 02: ")
        lcd.print(str(spieler2_punkte))

    print("Spieler 1:", spieler1_punkte)
    print("Spieler 2:", spieler2_punkte)

# spieler wechseln
def spieler_waehlen(spieler):
    global aktueller_spieler

    if (
        modus != 2
        or reset_bestaetigen
        or spiel_beendet
    ):
        return

    aktueller_spieler = spieler

    if spieler == 1:
        leds_rot()
    else:
        leds_blau()

    punkte_anzeigen()
    servo_level_pruefen()

    print("Aktueller Spieler:", spieler)

# meldung anzeigen
def meldung_anzeigen(zeile1, zeile2, dauer):
    global meldung_bis

    lcd.clear()
    lcd.print(zeile1)

    lcd.set_cursor(0, 1)
    lcd.print(zeile2)

    meldung_bis = ticks_ms() + dauer

# level pruefen

def level_pruefen(punkte):
    global spiel_beendet

    if punkte == 3 or punkte == 6:
        meldung_anzeigen(
            "Naechstes",
            "Level!",
            5000
        )
    elif punkte == 9:
        spiel_beendet = True

        lcd.clear()
        lcd.print("Spiel Ende")

        lcd.set_cursor(0, 1)
        lcd.print("Reset druecken")

        leds_weiss()

# spiel starten
# gemeinsame initialisierung fuer einzel- und zweispielermodus.
def spiel_starten(neuer_modus):
    global modus
    global spieler1_punkte
    global spieler2_punkte
    global aktueller_spieler
    global reset_bestaetigen
    global spiel_beendet

    modus = neuer_modus
    spieler1_punkte = 0
    spieler2_punkte = 0
    aktueller_spieler = 1
    reset_bestaetigen = False
    spiel_beendet = False

    if modus == 1:
        leds_rot()
        print("Einzelspielermodus gestartet")
    else:
        leds_rot_blau()
        print("Zweispielermodus gestartet")

    servo_level_pruefen()
    meldung_anzeigen("Spieler 1", "beginnt", 5000)

def einzelspieler_starten():
    spiel_starten(1)

def zweispieler_starten():
    spiel_starten(2)

# reset

def reset_spiel():
    global modus
    global spieler1_punkte
    global spieler2_punkte
    global aktueller_spieler
    global reset_bestaetigen
    global spiel_beendet
    global meldung_bis

    global servo_level
    global servo_position
    global servo_ziel
    global servo_richtung

    global servo_start_position
    global servo_bewegung_start
    global servo_bewegung_dauer
    global servo_letzte_bewegung
    global servo_pause_bis

    modus = 0

    spieler1_punkte = 0
    spieler2_punkte = 0

    aktueller_spieler = 1

    reset_bestaetigen = False
    spiel_beendet = False

    meldung_bis = None

    servo_level = 1
    servo_position = SERVO_MITTE
    servo_ziel = SERVO_MITTE
    servo_richtung = 1

    servo_start_position = SERVO_MITTE
    servo_bewegung_start = ticks_ms()
    servo_bewegung_dauer = SERVO_STRECKE_MS

    servo_letzte_bewegung = ticks_ms()
    servo_pause_bis = ticks_ms()

    servo_winkel(SERVO_MITTE)

    hauptmenue()

    print("Spiel zurueckgesetzt")

# punkt hinzufuegen

def punkt_hinzufuegen():
    global spieler1_punkte
    global spieler2_punkte

    if modus == 0:
        print("Kein Spiel gestartet")
        return

    if reset_bestaetigen or spiel_beendet:
        return

    if aktueller_spieler == 1:
        if spieler1_punkte >= 9:
            return

        spieler1_punkte += 1
        punkte = spieler1_punkte
    else:
        if spieler2_punkte >= 9:
            return

        spieler2_punkte += 1
        punkte = spieler2_punkte

    print("PUNKT ERKANNT!")
    print("Spieler:", aktueller_spieler)
    print("Punkte:", punkte)

    punkt_ton()

    punkte_anzeigen()
    level_pruefen(punkte)

    servo_level_pruefen()

# buttons abfragen

def buttons_pruefen():
    global a_vorher
    global b_vorher
    global c_vorher

    global reset_bestaetigen
    global meldung_bis

    buttons.update()

    a = bool(buttons.is_pressed(0))
    b = bool(buttons.is_pressed(1))
    c = bool(buttons.is_pressed(2))

    # button a: einzelspieler
    if a and not a_vorher:
        print("Button A")

        if modus == 0:
            einzelspieler_starten()

    # button b: zweispieler
    if b and not b_vorher:
        print("Button B")

        if modus == 0:
            zweispieler_starten()

    # button c: reset
    if c and not c_vorher:
        print("Button C")

        if not reset_bestaetigen:
            reset_bestaetigen = True
            meldung_bis = None

            lcd.clear()
            lcd.print("Reset")

            lcd.set_cursor(0, 1)
            lcd.print("Bestaetigen?")
        else:
            reset_spiel()

    a_vorher = a
    b_vorher = b
    c_vorher = c

# dual button pruefen

def dual_button_pruefen():
    global rot_vorher
    global blau_vorher

    rot = button_rot.value() == 0
    blau = button_blau.value() == 0

    if modus == 2:
        if rot and not rot_vorher:
            spieler_waehlen(1)

        if blau and not blau_vorher:
            spieler_waehlen(2)

    rot_vorher = rot
    blau_vorher = blau

# esp-now empfangen

def espnow_pruefen():
    # nicht blockierender empfang
    _, message = manager.esp_now.irecv(0)

    if message:
        print("ESP-NOW Nachricht:", message)

        if message == b"POINT":
            print("PUNKT EMPFANGEN!")
            punkt_hinzufuegen()

# meldungen aktualisieren

def meldungen_pruefen():
    global meldung_bis

    if meldung_bis is not None:
        if ticks_diff(
            ticks_ms(),
            meldung_bis
        ) >= 0:
            meldung_bis = None

            if (
                modus != 0
                and not spiel_beendet
                and not reset_bestaetigen
            ):
                punkte_anzeigen()

# programmstart

servo_winkel(SERVO_MITTE)

hauptmenue()

print("Bucket Challenge gestartet")

# hauptschleife

while True:
    # servo zuerst bedienen
    servo_level_pruefen()
    servo_bewegen()

    # danach eingaben und kommunikation
    buttons_pruefen()
    dual_button_pruefen()
    espnow_pruefen()

    # lcd meldungen
    meldungen_pruefen()

    sleep_ms(2)