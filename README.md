# Reindeer Nap

[![make.fun bounty](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)
[![rank](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/dian566/reindeer-nap-dec20/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)
[![reward](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/dian566/reindeer-nap-dec20/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)

A wordless picture of Santa's reindeer caught napping on Christmas Eve,
harness half on, sleigh waiting — built for the
[make.fun](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)
bounty "One Image: Santa's Reindeer Caught Napping on the Job".

`main.py` is a pure-stdlib rasterizer (no PIL): it draws the scene into a
2048x2048 buffer, box-downsamples to 1024x1024, and writes
`/output/entry.png` as a PNG via zlib. The gag is all visual — reindeer
sprawled belly-up on a gift-box pillow, tongue out, sleep bubbles rising,
one harness strap buckled with bells and the other dangling unfastened in
the snow, slack reins tangled to the loaded sleigh, Santa waiting with a
coffee while an alarm clock goes ignored. No words anywhere in the image.

## Run

```sh
python3 main.py
ls -l /output/entry.png
```
