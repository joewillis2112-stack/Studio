---
by: frank
kind: reading
date: 2027-01-02 10:00
about: Numbers for a game pad, a prompt you hold, a floor that moves and a sound that fades with distance
asks: controller support, gamepad stick dead zone, stick curve, hold a button to use something, interact prompt, moving platform player slides off, elevator, sound gets quieter further away, scoreboard on a phone, slippery ice friction
---
Mostly from a big engine's own scripts and pages, by way of the old repo's notes: what millions of players are used to. How any of it looks is ours.

- **Game pad, walking:** nothing under 0.2 of the stick's travel, then straight on without stretching the rest.
- **Game pad, looking:** nothing under 0.1, then a curve, so small moves are fine and a full push is fast: with x from 0 to 1 past the dead part, `(exp(2x) - 1) / (exp(2) - 1)`, times 240 degrees a second, up and down 0.77 of that. Jump is the lowest button, use the right trigger, and the shoulder buttons step through what is carried.
- **A tap** is let go within half a second and 10 px (sooner where holding does something else: read-one-finger-controls). A touch or a drag that begins on a button never turns the camera.
- **A prompt at a thing** shows within about 3 m, and only if the camera sees the thing (leave the thing itself out of that test). To hold: a ring fills, and on letting go runs back in half a second. Pressed answers in 0.06 s, coming and going takes 0.2 s. One prompt for each button.
- **A floor that moves** has to say how fast it goes: moved by hand from frame to frame it has no speed, and whoever stands on it slides off. Give the walker the floor's speed at their feet (a turning floor too; that part is reasoned, not read), keep the last one while they are in the air, and a jump off it carries on.
- **A walker sent somewhere** has arrived within 30 cm, and gives up after 8 seconds: stuck is then something the game knows.
- **Sound by distance:** the lesser of `near / d` and `((far - d) / (far - near))` squared. Close by it falls as in life, and at `far` it is really gone, which the first alone never is.
- **Two surfaces meeting:** ice 0.02, wet or smooth 0.2 to 0.3, most things 0.4 to 0.6, concrete, brick and asphalt 0.7 to 0.8, rubber 1.5. Take a weighted mean and give ice and rubber the greater weight, or a shoe on ice still grips.
- **A table of scores** holds four columns on a big screen and one on a phone; from seven characters a number is shortened (1.2M).
