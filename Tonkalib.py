from machine import Pin, PWM
led = Pin("LED", Pin.OUT)

class _Motor:
    def __init__(self, pin_a, pin_b):
        self._a = PWM(Pin(pin_a))
        self._b = PWM(Pin(pin_b))
        self._a.freq(1000)
        self._b.freq(1000)

    def drive(self, speed):
        if speed > 100:
            speed = 100
        if speed < -100:
            speed = -100
        duty = int(abs(speed) / 100 * 65535)
        if speed >= 0:
            self._a.duty_u16(duty)
            self._b.duty_u16(0)
        else:
            self._a.duty_u16(0)
            self._b.duty_u16(duty)

    def stop(self):
        self._a.duty_u16(0)
        self._b.duty_u16(0)

class _Servo:
    def __init__(self, pin, hz=50, step=2, min_angle=0, max_angle=180, start=90):
        self._servo = PWM(Pin(pin))
        self._servo.freq(hz)
        self._step = step
        self._min = min_angle
        self._max = max_angle
        self._angle = start
        self.angle(start)

    def angle(self, pos):
        # Clamp to this servo's safe range
        if pos < self._min:
            pos = self._min
        if pos > self._max:
            pos = self._max
        self._angle = pos
        pos_buffer = (pos / 180) * 6552
        self._servo.duty_u16(int(pos_buffer) + 1638)

    # All kid's control options route through angle for clamping
    def set(self, pos):
        self.angle(pos)

    def forwards(self):
        self.angle(self._angle + self._step)

    def backwards(self):
        self.angle(self._angle - self._step)

class Drivetrain:
    def __init__(self):
        self.front_left  = _Motor(11, 15)
        self.front_right = _Motor(14, 10)
        self.back_left   = _Motor(1, 3)
        self.back_right  = _Motor(2, 0)
        self._all = (self.front_left, self.front_right,
                     self.back_left, self.back_right)

    def stop(self):
        for m in self._all:
            m.stop()

    def default(self, x, y):
        forward = -y * 100
        turn = x * 100

        left = forward + turn
        right = forward - turn

        # Keep each side within -100..100 without clipping the turn feel.
        biggest = max(abs(left), abs(right), 100)
        left = left / biggest * 100
        right = right / biggest * 100

        self.front_left.drive(left)
        self.back_left.drive(left)
        self.front_right.drive(right)
        self.back_right.drive(right)

class Arm:
    def __init__(self):
        # Each joint is a servo that owns its own angle, step, and range.
        self.turret      = _Servo(9, start=90)   # arm motor 1
        self.shoulder    = _Servo(8, start=150)   # arm motor 2
        self.elbow       = _Servo(7, start=10)   # arm motor 3
        self.wrist_roll  = _Servo(6, start=110)   # arm motor 4 (micro)
        self.wrist_pitch = _Servo(5, start=90)   # arm motor 5 (micro)
        self.claw        = _Servo(4, step=1, min_angle=90, max_angle=160, start=85)  # claw (micro)

    def open_claw(self):
        self.claw.set(160)

    def close_claw(self):
        self.claw.set(20)

class Robot:
    def __init__(self):
        self.drivetrain = Drivetrain()
        self.arm = Arm()

    def stop(self):
        # Safe state: cut all drive motors. (Servos hold their position.)
        self.drivetrain.stop()

#Controller
class Stick:
    # One thumbstick. x is left/right, y is up/down, each -1.0 .. 1.0
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
    def update(self, x, y):
        self.x = float(x)
        self.y = float(y)
class Controller:
    def __init__(self):
        self.a = False
        self.b = False
        self.x = False
        self.y = False
        self.up = False
        self.down = False
        self.left = False
        self.right = False
        self.lb = False
        self.rb = False
        self.lt = False
        self.rt = False
        self.start = False
        self.select = False
        self.led_button = False
        self.left_stick = Stick()
        self.right_stick = Stick()

    def update(self, data):
        self.a = bool(data.get("a", False))
        self.b = bool(data.get("b", False))
        self.x = bool(data.get("x", False))
        self.y = bool(data.get("y", False))
        self.up = bool(data.get("up", False))
        self.down = bool(data.get("down", False))
        self.left = bool(data.get("left", False))
        self.right = bool(data.get("right", False))
        self.lb = bool(data.get("lb", False))
        self.rb = bool(data.get("rb", False))
        self.lt = bool(data.get("lt", False))
        self.rt = bool(data.get("rt", False))
        self.start = bool(data.get("start", False))
        self.select = bool(data.get("select", False))
        # Update both sticks from the same data packet.
        self.left_stick.update(data.get("lx", 0.0), data.get("ly", 0.0))
        self.right_stick.update(data.get("rx", 0.0), data.get("ry", 0.0))
        self.led_button = bool(data.get("led_button", False))

# Shared objects to simplify Robot.py
controller = Controller()
robot = Robot()
