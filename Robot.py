from tonkalib import robot, controller

def loop():
    print("the robot loop is running")
    robot.drivetrain.default(-controller.left_stick.x, -controller.left_stick.y)
    
    if controller.rt:
        robot.arm.claw.forwards()

    if controller.lt:
        robot.arm.claw.backwards()

    if controller.lb:
        robot.arm.wrist_roll.forwards()

    if controller.rb:
        robot.arm.wrist_roll.backwards()

    if controller.x:
        robot.arm.elbow.forwards()

    if controller.b:
        robot.arm.elbow.backwards()

    if controller.y:
        robot.arm.wrist_pitch.forwards()

    if controller.a:
        robot.arm.wrist_pitch.backwards()

    if controller.right_stick.y >0.3:
        robot.arm.shoulder.forwards()

    if controller.right_stick.y <-0.3:
        robot.arm.shoulder.backwards()

    if controller.right_stick.x >0.3:
        robot.arm.turret.forwards()

    if controller.right_stick.x <-0.3:
        robot.arm.turret.backwards()


    
