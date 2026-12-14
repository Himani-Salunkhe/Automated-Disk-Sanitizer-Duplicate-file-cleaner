# Automated Disk Sanitizer and Duplicate File Cleaner

Python automation script that periodically scans a directory, detects duplicate files by SHA-256 checksum, deletes duplicate copies, creates a timestamped log file, and sends the log by email.

The script keeps the first file found for each checksum and removes the remaining copies.

## Features

- Recursively scans a directory and its subdirectories
- Groups identical files using SHA-256 checksums
- Deletes duplicate copies while keeping one original
- Creates timestamped `.log` reports in the `Marvellous` directory
- Emails the report as a UTF-8 plain-text `.txt` attachment through Gmail SMTP
- Validates the receiver email address, including domain deliverability
- Reads and validates Gmail sender credentials from environment variables
- Runs repeatedly at a configurable interval using `schedule`
- Provides command-line help options

## Project Structure

```text
Automated Disk Sanitizer-Duplicate file cleaner/
|-- DuplicateFileRemoval.py
|-- DuplicateFiles/
|-- Marvellous/
|-- requirements.txt
|-- README.md
`-- .gitignore
```

## Requirements

- Python 3.8 or newer
- Windows PowerShell or Command Prompt
- Internet access
- A Gmail account with 2-Step Verification and a Google-generated 16-character App Password
- Two environment variables:
  - `GMAIL_SENDER_EMAIL`
  - `GMAIL_APP_PASSWORD`

Install the project dependencies:

```powershell
cd "e:\Github_Repos\Automated Disk Sanitizer-Duplicate file cleaner"
python -m pip install -r requirements.txt
```

## Run the Script

Open PowerShell in the project directory and use:

```powershell
python DuplicateFileRemoval.py "<AbsoluteDirectoryPath>" <IntervalInMinutes> "<ReceiverEmailAddress>"
```

Example:

```powershell
python DuplicateFileRemoval.py "e:\Github_Repos\Automated Disk Sanitizer-Duplicate file cleaner\DuplicateFiles" 10 "receiver@example.com"
```

The script:

1. Checks that the provided path is a directory.
2. Waits for the configured interval before running its first scheduled scan.
3. Compares file contents using SHA-256 checksums.
4. Removes duplicate copies.
5. Writes a report to `Marvellous\DuplicateRemovalLog_<timestamp>.log`.
6. Emails a UTF-8 plain-text `.txt` attachment containing the report.
7. Continues running until stopped.

Stop the running script with `Ctrl+C`.

## Command-Line Help

Display detailed help:

```powershell
python DuplicateFileRemoval.py --h
```

Display usage information:

```powershell
python DuplicateFileRemoval.py --u
```

The usage requires all three arguments:

```text
python DuplicateFileRemoval.py <AbsoluteDirectoryPath> <TimeIntervalInMinutes> <ReceiverEmailAddress>
```

## Example Scanned Log

The script creates reports such as:

```text
Marvellous/DuplicateRemovalLog_<dd_mm_yyyy_HH_MM_SS>.log
```

A report includes:

- Directory scan start and completion times
- Scanned directory path
- Total number of files scanned
- Duplicate file copies found
- Duplicate file paths
- SHA-256 checksum values
- Number of duplicate files deleted

## Safety Notice

This script deletes files permanently. It does not move duplicates to a recycle bin or backup folder.

Test it with a copy of a directory before running it on important data. The script keeps the first file encountered and deletes the other files with the same checksum.

## Email Configuration

The script uses Gmail SMTP over SSL on port `465`. Set both environment variables before running it:

In **Command Prompt**, use the sender address and Google-generated App Password for the same account:

```cmd
set "GMAIL_SENDER_EMAIL=your-account@gmail.com" && set "GMAIL_APP_PASSWORD=your-16-character-app-password"
python DuplicateFileRemoval.py "C:\Path\To\Folder" 10 "receiver@example.com"
```

The App Password is not your regular Google password. Create one in [Google Account App Passwords](https://myaccount.google.com/apppasswords); it requires 2-Step Verification. The script removes spaces from the value and requires 16 characters. CMD `set` applies the variables only to the current window.

In **PowerShell**, set the variables this way:

```powershell
$env:GMAIL_SENDER_EMAIL = "your-account@gmail.com"
$env:GMAIL_APP_PASSWORD = "your-16-character-app-password"
python DuplicateFileRemoval.py "C:\Path\To\Folder" 10 "receiver@example.com"
```

The script validates the receiver email and checks the sender credentials before scheduling begins. The local report remains a `.log` file; the emailed attachment uses `.txt` so it opens as plain text in more mail and mobile apps. Never commit real passwords or App Passwords to a Git repository.
