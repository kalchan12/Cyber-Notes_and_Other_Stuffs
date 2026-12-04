# The Foothold 03

- **Category:** Forensics / Windows Event Log Analysis
- **Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)
- **Artifact:** `security_events.evtx`
- **Flag format:** `EACAS{...}`

## Overview

After the payload from *The Download 02* ran, the attacker set up persistence with a Windows Scheduled Task. The goal was to pull the malicious task's name from the exported Security event log.

## Analysis

Windows logs scheduled task creation under **Event ID 4698**, which stores both the task name and the full XML definition in UTF-16LE. Searching UTF-16LE strings in `security_events.evtx` turned up one suspicious task right away:

```bash
strings -el security_events.evtx | grep -A 35 -B 5 'System_Telemetry_Updater'
```

Relevant excerpt from the task XML:

```xml
\System_Telemetry_Updater<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.3" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Microsoft Windows System Telemetry Update Service.</Description>
    <URI>\System_Telemetry_Updater</URI>
  </RegistrationInfo>
  <Triggers>
    <LogonTrigger>
      <Enabled>true</Enabled>
    </LogonTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <UserId>S-1-5-18</UserId>
      <RunLevel>HighestAvailable</RunLevel>
      <LogonType>InteractiveToken</LogonType>
    </Principal>
  </Principals>
  <Settings>
    ...
    <Hidden>true</Hidden>
    ...
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>C:\Windows\System32\calc.exe</Command>
    </Exec>
  </Actions>
</Task>
```

It masquerades as a Microsoft telemetry service (`System_Telemetry_Updater`), runs hidden (`<Hidden>true</Hidden>`) on logon, and executes with `SYSTEM` privileges (`S-1-5-18`, `HighestAvailable`).

## Flag

```text
EACAS{****************}
```
