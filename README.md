<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/hero-narrow.svg">
  <img src="assets/hero.svg" width="100%" alt="Bacem Garrouch. When have you seen enough to act? Forty noisy evidence paths wander until each one crosses a line marked act or a line marked hold. A few cross the wrong one.">
</picture>
</p>

Most hard engineering problems come down to that question. A sensor drifts, a robot goes silent, an invoice looks almost right. Waiting costs something and so does being wrong, and the evidence is never complete.

I study industrial engineering at ENIT, in Tunis. The field taught me to see factories, networks and organisations as systems that make decisions, and mathematics gave me ways to say how good a decision is. So I work between the two, with statistics, optimization, algorithms and machine learning, and I pick the tool after I understand the mechanism.

The picture above is Abraham Wald's sequential test, built in the 1940s to inspect production with fewer samples. It runs again every day with new data. It gets some cases wrong, by design, at a rate you choose in advance. I like methods that tell you that.

Three projects, three answers to the question. In all three figures, <b>blue is evidence being held</b> and <b>orange is the moment the system commits</b>.

<br>

## LivingMap

**When the witness is gone, trust what it wrote down.**

<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/livingmap-narrow.svg">
  <img src="assets/livingmap.svg" width="100%" alt="Plan of a mine from a recorded simulation. A scout robot leaves nine beacons and is destroyed at 1:19. Two rescue robots follow the beacons, put out a fire at 1:51, reach two victims at 2:40 and 2:59, avoid the gas and are home at 3:35.">
</picture>
</p>

A scout robot maps a mine with no GPS and drops radio beacons as it goes. Each beacon holds 33 bytes: what is here, where it is, when it was seen, and a checksum. Then the scout is destroyed. The rescue robots finish the mission from the beacons and the last map it sent.

The part I find interesting is that memories age. A fire report is fresh for one minute and a blocked passage for fifteen. An old hazard still gets avoided, because a stale fire is still a fire.

*Team project, simulation phase. I worked on the command post and its dashboard. The figure is a real run of the project's ROS-free simulator.*

[Code](https://github.com/BacemGarrouch/LivingMapCommandras-) · [Beacon protocol](https://github.com/BacemGarrouch/LivingMapCommandras-/blob/main/docs/beacon_protocol.md)

<br>

## PyroNet

**One loud signal is a suspicion. Two quiet ones that agree are a fire.**

<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/pyronet-narrow.svg">
  <img src="assets/pyronet.svg" width="100%" alt="Fire probability from gas alone over ten simulated minutes. A lighter reaches 0.68 and is held as suspected because only gas is present. Smouldering litter is called a fire after 86 seconds at 0.32, because carbon monoxide agrees with gas.">
</picture>
</p>

Low-cost sensor nodes at the edge of a forest, meant to catch smouldering litter before anyone can see smoke, and to raise the alarm by radio without internet.

In simulation, a lighter pushes the gas model higher than the first minute and a half of a smouldering fire does. No threshold on that one number separates them early. So the system asks for two different kinds of evidence, held for three of the last five readings, and calls the fire while the gas model alone is still unsure.

*Team project for the TSYP14 NEXUS challenge. I worked on the models, data and notebooks. The figure replays the project's own simulator through its real pipeline.*

[Code](https://github.com/yosr580/PyroNet) · [Prediction models](https://github.com/yosr580/PyroNet/blob/main/docs/PREDICTION_MODEL_GUIDE.md)

<br>

## Tunance

**If the agent can be fooled, the agent should not hold the keys.**

<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/tunance-narrow.svg">
  <img src="assets/tunance.svg" width="100%" alt="Risk scores of 63 sealed test cases. Of 39 attacks, 22 are blocked, 12 go to a human and 5 are missed with a score of zero. Of 24 legitimate payments, 20 are allowed, 4 go to a human and none is blocked.">
</picture>
</p>

A finance agent that reads invoices can be steered by one hidden line in a PDF. Tunance sits between the agent and the payment gateway. Seven detectors report findings, a deterministic rule combines them, and the gateway refuses any payment without a signed approval. A language model may raise the risk. It can never lower it.

The figure shows every case in the sealed test set, including the failures. All five missed attacks scored exactly zero. The rule for weighing evidence never got a say, because no detector produced any. That tells you where to work next.

*Team project, TuniHack 12.0, synthetic data. I worked on the problem framing and policy rules, the risk engine, and the pitch and report.*

[Code](https://github.com/Yahya8bit/detection-tunihack) · [Evaluation](https://github.com/Yahya8bit/detection-tunihack/blob/main/docs/EVAL_REPORT.md)

<br>

## Smaller instruments

**[Offlinex](https://github.com/eyahemri-svg/Offlinex-Hackathon-Out-Of-Brief)** ranks billboards and radio slots with Thompson sampling, which explores options in proportion to the chance that they are best. Audience data is simulated and labelled that way. *Hackathon team. I worked across the models, backend and frontend.*

**[Derja bot](https://github.com/BacemGarrouch/derja-discord-bot)** translates Tunisian Arabic on Discord, including the kind written with digits for letters. It checks a hand-written glossary first and asks a language model second. *Solo.*

**[CGI ENIT](https://github.com/BacemGarrouch/CGI-ENIT)** is a member space for ENIT's industrial engineering club: events with waiting lists, shared project boards, attendance and points. *Solo, demo stage.*

<br>

## What it is made of

<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/methods-narrow.svg">
  <img src="assets/methods.svg" width="100%" alt="Graph linking methods to projects to tools. Error-detecting codes appear in LivingMap, PyroNet and Tunance; evidence fusion and drift tests in PyroNet and Tunance. Python is used in four projects.">
</picture>
</p>

Every link was checked in the code. Team repositories include my teammates' work, so read this as the ground I have worked on, not a list of claims.

<br>

## Still open

Questions these projects left me with.

- **How do you score silence?** Tunance flags a file it cannot open, but a file it reads and finds nothing in passes as safe. Those five missed attacks passed that way.
- **When should a robot stop believing a memory?** LivingMap ages its beacons by the clock. It cannot yet let a sensor contradict one.
- **Does a model trained on laboratory fires survive a forest?** PyroNet rescales every gas to its sensor's own noise so that it might. Only field data will tell.

<br>

<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/route-narrow.svg">
  <img src="assets/route.svg" width="100%" alt="Contribution calendar with the shortest route through all active days, computed fresh each day.">
</picture>
</p>

The contribution snake, treated as the routing problem it is.

<br>

The figures are drawn by [a small Python program](apparatus) in this repository, with no dependencies and no external services.

[LinkedIn](https://www.linkedin.com/in/bacem-garrouch-771a45280)
