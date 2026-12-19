# ChessEngine
Python 3 UCI chess engine, initially created by [Alain Lou](https://github.com/alainlou/).

[Installation of Partner'27](./docs/INSTALL.md)
[Installation of Lichess Bot](./docs/LICHESS-BOT.md)

## Introduction
There are three main subtasks in this repository:
1. Board evaluation
2. Move generation using search algorithms (pruning and other heuristic analysis)
3. Opening database

This is a Universal Chess Interface engine and uses the [lichess-bot bridge](https://github.com/careless25/lichess-bot) to play on lichess.org.

## Requirements:
1. [python-chess](https://github.com/niklasf/python-chess) for board representation
2. [lichess-bot](https://github.com/careless25/lichess-bot) if you want it to play as a bot on lichess

## My own extensions
There is my plan
- [X] Document installation of both Partner'27 and Lichess Bot
- [X] Adds Polyglot opening book [ChrisWhittington/polyglot-books on GitHub](https://github.com/ChrisWhittington/polyglot-books/), [book.bin created by Jeroen Noomen for Rebel](https://github.com/ChrisWhittington/polyglot-books/releases/latest/download/book.zip)
- [X] Evaluate this Engine through a Lichess Bot, as-is : 1400-1600 ELO
- [ ] Evaluate the value added by my own big Opening Library (and reevaluate it if needed)
- [X] Evaluate through ordered move list
- [ ] Do a quiescence search, using time provided by ordered move list
- [ ] Extends the evaluation function
- [ ] Go to Monte-Carlo to enjoy life, and moreover fine-tune evaluation parameters (old and new)
- [ ] If successful (and drunk !), port it to C++
- [ ] If CUI (Coding Under Influence), make the C++ port works on ESP32

## AI disclaimer
I use AI in each and every phase of the development, including agentic coding.
So maybe this qualify for AI slop ? Your call !
But each commit have been reviewed by me, if not in part or entirely wrote by myself, and under my personal responsibility and my name.

AI used :
- Qwen 4 35b A3b (local), through LM Studio Bionic
- Sonnet 5.5 (Anthropic cloud) for organizing ideas, no code, through Claude Code
- Quen 3.8 27b (local) for some unsuccesfull tries, through LM Studio Bionic, don't work as expected
