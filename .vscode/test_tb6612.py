from machine import Pin, PWM
import time

#  CLEAN MAP 
STBY = Pin(14, Pin.OUT)

# Motor A
AIN1 = Pin(21, Pin.OUT)
AIN2 = Pin(22, Pin.OUT)
PWMA = PWM(Pin(20))
PWMA.freq(1000)

# Motor B
BIN1 = Pin(11, Pin.OUT)
BIN2 = Pin(12, Pin.OUT)
PWMB = PWM(Pin(10))
PWMB.freq(1000)


def stop_all():
    PWMA.duty_u16(0)
    PWMB.duty_u16(0)
    AIN1.off(); AIN2.off()
    BIN1.off(); BIN2.off()

print("Enable TB6612 (STBY=HIGH)")
STBY.on()
time.sleep(0.3)

print("Motor A forward 2s")
AIN1.on(); AIN2.off()
PWMA.duty_u16(50000)
time.sleep(2)
stop_all()
time.sleep(1)

print("Motor B forward 2s")
BIN1.on(); BIN2.off()
PWMB.duty_u16(50000)
time.sleep(2)
stop_all()

print("Disable TB6612 (STBY=LOW)")
STBY.off()
print("Done")
