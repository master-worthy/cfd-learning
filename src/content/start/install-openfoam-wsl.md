---
title: Installing OpenFOAM on Windows with WSL
description: Running OpenFOAM ESI and Foundation inside Windows Subsystem for Linux.
order: 11
topics: [installation, openfoam, wsl]
status: draft
---

OpenFOAM runs natively on Linux. On Windows the easy route is **WSL 2** with Ubuntu.

1. Install WSL with Ubuntu from Microsoft's official WSL instructions.
2. Inside Ubuntu, install OpenFOAM from the official pages: ESI releases from openfoam.com ("current release"), Foundation releases from openfoam.org ("download"). Both provide Ubuntu packages.
3. Work in your Linux home folder (`~/run/…`), not under `/mnt/c/…`: file I/O through the Windows mount is much slower.
4. Open results in ParaView for Windows through `\\wsl$\Ubuntu\home\<you>\run\…\case.foam`.
5. Test with the L1-P01 case: `./Allrun` inside `cavity_Re100` should end with "converged in …".

<span class="todo">TO DEFINE</span> Exact package commands for the current ESI and Foundation releases, written from the owner's working setup (project/07-environment.md).
