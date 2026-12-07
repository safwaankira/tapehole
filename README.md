# TapeHole

**Check a TapeOut container before you send it OKB.**

On X Layer, OKB sent to a TapeOut container that was never opened arrives fine but can't be moved out: every withdrawal reverts with `NotPaid()`. TapeKit's own TapeSend client warns its users, but other wallets, explorers and apps don't, and a container deployed without `open()` has code at its address, so "is it deployed?" checks pass. This is [TapeKit issue #5](https://github.com/TapeOutProtocol/TapeKit/issues/5), confirmed by a maintainer on 28 Sep 2026 and still open. TapeHole is the missing warning: paste a `.tape` name or a container address and get a verdict in one click.

## What the full scan found (X Layer mainnet, block 77,912,736)

| | |
|---|---|
| Processors in the TapeOut factory | 501 (379 have circuits) |
| Circuit containers checked | 12,716 |
| Opened (safe to send to) | 249 |
| Not opened (funds sent there get stuck) | 12,467 |
| Deployed without `open()`: look live, are receive-only | 56, all on one processor (BEM OTC) |
| OKB already stuck in unopened containers | 0.1196 OKB in 3 containers, each holding less than the 0.08 OKB fee it costs to unlock |

Every number comes from `snapshot.json`, which the scripts in `scan/` produce. Re-run them to check.

## Try it

Live page: https://safwaankira.github.io/tapehole/ (no wallet, no login). Demo video (56 s, captioned): https://safwaankira.github.io/tapehole/demo.mp4

Open the page, then click **Try a stuck one**. Or paste any of:

- `13.2.101.tape`: opened, safe (Khasi's membership circuit)
- `0x23aabf6815bbc97abbb3c35cfd219bf4fe685fcd`: unopened, already holds 0.071 OKB
- `5.2.80.tape`: deployed through the ERC-6551 registry without `open()`, so it has code and looks live, but is receive-only

## How the check works (`index.html`)

1. A name `ID.2.CPU.tape` becomes a processor through the factory's `cpuAt(CPU)`. A container address is mapped back to its circuit through ERC-6551 `token()`, then confirmed with the opener's `accountOf(processor, ID)`, so a contract that only claims to be a container fails the check.
2. Reads the opener's `isOpened`, the container's balance and code, and DomainBinding's `containerPaidUntil` (expired sites get a warning).
3. Every read goes to both independent X Layer operators (OKX and dRPC) at the same block. If they disagree or one is down, TapeHole says so rather than guessing.
4. Where the browser can't reach X Layer (a sandboxed viewer), the page answers from `snapshot.json` and says which block the answer is from.

TapeOut contracts read: factory `0x1f09DAeFA827f02CBb40967cc91b259763760761`, opener `0x536adD8F30f03b69f6fbF29d425A816A0dC50106`, DomainBinding `0x68809Fd2fb343aA57D0aeB7f33Defe477c9666f9`, plus every processor contract the factory lists.

Read-only: `eth_call`, `eth_getBalance`, `eth_getCode`, `eth_blockNumber`. No wallet, no keys, no transactions, no OKB spent.

## Reproduce the numbers (`scan/`)

Python 3, standard library only.

```
python3 scan/1_processors.py      # 501 processors from the factory -> cpus.json
python3 scan/2_circuits.py        # circuitInfo(1..40) per processor -> circuits.json
python3 scan/2b_circuits_deep.py  # processors that hit 40, up to 600
python3 scan/2c_circuits_large.py # the three that hit 600, until the IDs run out
python3 scan/3_containers.py      # accountOf + isOpened + balance + code for every circuit
```

## Who pays

Wallets and DeWEB apps that let people send to `.tape` names. The page is free for people. The paid product is the same check as an API and a drop-in pre-send widget, at a flat monthly fee per app, priced below one support ticket about lost funds.

## What it doesn't do

- It doesn't recover funds. The recovery path (pay the 0.08 OKB `open()` fee, then withdraw) is described in issue #5; the holder has to do it.
- It checks X Layer only (area code 2).
- Circuit IDs are scanned upward from 1 until the first missing ID, so a processor that skipped IDs could have circuits the scan didn't reach.

## Built on

- [TapeKit](https://github.com/TapeOutProtocol/TapeKit) (MIT): the TapeOut spec, selectors and contract addresses.
- [TapeGuard for X Layer](https://github.com/0xdegengod/tapeguard-xlayer) (MIT): selector list and the two-operator quorum idea.

New in this project, built during the event (logo rendered in Blender, `logo_blender.py`): the pre-send verdict, the look-alike check, the full-chain container scan and the stuck-funds board.

## License

MIT
