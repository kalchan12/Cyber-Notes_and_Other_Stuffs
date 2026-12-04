# The Foothold 03 — Writeup

**Category:** Forensics / Windows Event Log Analysis  
**Event:** East Africa Cybersecurity and AI Summit CTF 2026 (*Operation Telecom Takedown*)  
**Flag Format:** `EACAS{...}`

## Challenge Description

> After the malicious file from The Download 02 was executed, it didn't just run once—the attacker wanted to make sure they could get back in even after a reboot.
>
> The malware created a Windows Scheduled Task that runs every time the system starts up, calling back to the attacker's server. This is how the attacker maintained persistent access to the network for days before deploying the ransomware.
>
> We've exported the Windows Security Event Logs from the compromised workstation. Find the name of the malicious scheduled task the attacker created.

## Artifacts

- `artifacts/security_events.evtx` — Exported Windows Security Event Log.

## Analysis

In Windows Security Event Logs, **Event ID 4698** records the creation of a scheduled task and logs both `TaskName` and the full `TaskContent` XML in UTF-16LE.

Extracting UTF-16LE strings from `artifacts/security_events.evtx`:

```bash
strings -el security_events.evtx | grep -A 35 -B 5 'System_Telemetry_Updater'
```

This reveals a single scheduled task creation event (`TaskName` / `<URI>`):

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

The task is configured to run hidden (`<Hidden>true</Hidden>`) as `NT AUTHORITY\SYSTEM` (`S-1-5-18`) with `HighestAvailable` privileges on logon (`<LogonTrigger>`), masquerading as a legitimate Microsoft telemetry service under the name **`System_Telemetry_Updater`**.

## Flag

```text
EACAS{System_Telemetry_Updater}
```
