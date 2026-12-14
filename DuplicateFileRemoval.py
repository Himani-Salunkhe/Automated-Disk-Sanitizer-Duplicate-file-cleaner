####################################################################################
#
#   Importing required libraries
#
####################################################################################

import sys
import os
import hashlib
import datetime
import time
import schedule
import smtplib
from email.message import EmailMessage
from email_validator import validate_email, EmailNotValidError

########################################################################################################################
#
#   Function Name : Check_Email
#   Input         : email id
#   Description   : Checks if an email address is properly formatted and has a real,active domain that can receive mail
#   Date          : 19/07/2026
#   Author        : Himani Ramesh Salunkhe
#
########################################################################################################################

def Check_Email(email):
    try:
        email_info = validate_email(email, check_deliverability=True)
        return email_info.normalized
    except EmailNotValidError:
        return None

########################################################################################################################
#
#   Function Name : Get_Mail_Credentials
#   Input         : None
#   Description   : Reads the Gmail sender address and app password from environment variables
#
########################################################################################################################

def Get_Mail_Credentials():
    SenderEmail = os.environ.get("GMAIL_SENDER_EMAIL", "").strip()
    AppPassword = "".join(os.environ.get("GMAIL_APP_PASSWORD", "").split())

    if not SenderEmail or not AppPassword:
        raise RuntimeError(
            "Set GMAIL_SENDER_EMAIL and GMAIL_APP_PASSWORD environment variables before running the script."
        )
    if len(AppPassword) != 16:
        raise ValueError(
            "GMAIL_APP_PASSWORD must be a Google-generated 16-character App Password."
        )

    return SenderEmail, AppPassword

##########################################################################################################################################################
#
#   Function Name : CalculateChecksum
#   Input         : FileName
#   Description   : Creates a SHA-256 fingerprint of a file's contents to detect duplicates with different names
#   Date          : 19/07/2026
#   Author        : Himani Ramesh Salunkhe
#
##########################################################################################################################################################

def CalculateChecksum(FileName):
    hObj = hashlib.sha256()
    with open(FileName, "rb") as fObj:
        Buffer = fObj.read(1024)
        while len(Buffer) > 0:
            hObj.update(Buffer)
            Buffer = fObj.read(1024)
    return hObj.hexdigest()

##################################################################################################################################
#
#   Function Name : FindDuplicate
#   Input         : DirectoryName
#   Description   : Function scans a folder and group identical files together by comparing their digital fingerprints(checksums)
#   Date          : 19/07/2026
#   Author        : Himani Ramesh Salunkhe
#
###################################################################################################################################

def FindDuplicate(DirectoryName):
    if not os.path.exists(DirectoryName):
        raise FileNotFoundError("The directory does not exist: " + DirectoryName)
    if not os.path.isdir(DirectoryName):
        raise NotADirectoryError("The provided path is not a directory: " + DirectoryName)
    
    Duplicate = {}

    for FolderName, SubFolder, Filename in os.walk(DirectoryName):
        for fName in Filename:
            fName = os.path.join(FolderName,fName)
            Checksum = CalculateChecksum(fName)
            if Checksum in Duplicate:
                Duplicate[Checksum].append(fName)
            else:
                Duplicate[Checksum] = [fName]

    return Duplicate

#######################################################################################################################################
#
#   Function Name : DeleteDuplicate
#   Input         : DirectoryName,ReceiverEmail
#   Description   : Function finds duplicate files in a folder,deleted all extra copies while keeping one original,and logs the results
#   Date          : 19/07/2026
#   Author        : Himani Ramesh Salunkhe
#
########################################################################################################################################

def DeleteDuplicate(DirectoryName, ReceiverEmail):
    if not os.path.exists(DirectoryName):
        raise FileNotFoundError("The directory does not exist: " + DirectoryName)
    if not os.path.isdir(DirectoryName):
        raise NotADirectoryError("The provided path is not a directory: " + DirectoryName)

    ReceiverEmail = Check_Email(ReceiverEmail)
    if not ReceiverEmail:
        raise ValueError("The receiver email address is invalid or its domain cannot receive mail.")
    Get_Mail_Credentials()

    Scanning_StartTime = datetime.datetime.now().strftime("%d_%m_%Y_%H_%M_%S")
    MyDict = FindDuplicate(DirectoryName)
    Result = [(Checksum, FileNames) for Checksum, FileNames in MyDict.items() if len(FileNames) > 1]
    Scanning_CompletionTime = datetime.datetime.now().strftime("%d_%m_%Y_%H_%M_%S")
    NameOfDirectoryScanned = DirectoryName
    TotalNumberOfFilesScanned = sum(len(FileNames) for FileNames in MyDict.values())
    TotalNumberOfDuplicateFilesFound = sum(len(FileNames) - 1 for Checksum, FileNames in Result)
    TotalDeleted = 0

    for Checksum, FileNames in Result:
        for FileName in FileNames[1:]:
            os.remove(FileName)
            TotalDeleted += 1

    print("Total deleted files : ", TotalDeleted)   
    CreateLogDirectory(
        Scanning_StartTime,
        Scanning_CompletionTime,
        NameOfDirectoryScanned,
        TotalNumberOfFilesScanned,
        TotalNumberOfDuplicateFilesFound,
        Result,
        TotalDeleted,
        ReceiverEmail
    )

###################################################################################################################################################################################################################
#
#   Function Name : CreateLogDirectory
#   Input         : Scan details, duplicate file details, deletion count, and receiver email
#   Description   : Function saves timestamped summary report of the duplicate file scan into a "Marvellous" folder and emails it to the receiver
#   Date          : 19/07/2026
#   Author        : Himani Ramesh Salunkhe
#
###################################################################################################################################################################################################################

def CreateLogDirectory(Scanning_StartTime, Scanning_CompletionTime, NameOfDirectoryScanned, TotalNumberOfFilesScanned, TotalNumberOfDuplicateFilesFound, DuplicateFileDetails, TotalDeleted, ReceiverEmail):
    current_datetime = datetime.datetime.now()

    timestamp = current_datetime.strftime("%d_%m_%Y_%H_%M_%S")
    log_filename = f"DuplicateRemovalLog_{timestamp}.log"

    if not os.path.exists("Marvellous"):
        os.makedirs("Marvellous")

    destination_path = os.path.join("Marvellous", log_filename)
    DuplicateDetails = "\n".join(
        f"{Checksum}: {', '.join(FileNames)}"
        for Checksum, FileNames in DuplicateFileDetails
    )
    log_message = (
        f"Starting time of directory scanning: {Scanning_StartTime}\n"
        f"Completion time of directory scanning: {Scanning_CompletionTime}\n"
        f"Name of the directory scanned: {NameOfDirectoryScanned}\n"
        f"Total number of files scanned: {TotalNumberOfFilesScanned}\n"
        f"Duplicate file copies found: {TotalNumberOfDuplicateFilesFound}\n"
        f"Duplicate file details:\n{DuplicateDetails}\n"
        f"Total number of duplicate files deleted: {TotalDeleted}\n"
    )

    with open(destination_path, "w", encoding="utf-8") as log_file:
        log_file.write(log_message)

    Send_mail(
        destination_path,
        ReceiverEmail,
        Scanning_StartTime,
        Scanning_CompletionTime,
        NameOfDirectoryScanned,
        TotalNumberOfFilesScanned,
        TotalNumberOfDuplicateFilesFound,
        TotalDeleted
    )


#####################################################################################################################################################################################################
#
#   Function Name : Send_mail
#   Input         : destination_path, ReceiverEmail, Scanning_StartTime, Scanning_CompletionTime, NameOfDirectoryScanned, TotalNumberOfFilesScanned, TotalNumberOfDuplicateFilesFound, TotalDeleted
#   Description   : Function builds an email with the scan statistics,attaches the generated .log file,and sends it to the receiver using Gmail
#   Date          : 19/07/2026
#   Author        : Himani Ramesh Salunkhe
#
#####################################################################################################################################################################################################

def Send_mail(destination_path, ReceiverEmail, Scanning_StartTime, Scanning_CompletionTime, NameOfDirectoryScanned, TotalNumberOfFilesScanned, TotalNumberOfDuplicateFilesFound, TotalDeleted):
    SenderEmail, AppPassword = Get_Mail_Credentials()

    body = f"""Jay Ganesh,

            The duplicate-file removal operation has been completed successfully.

            Operation Statistics
            --------------------
            Starting time of directory scanning : {Scanning_StartTime}
            Completion time of directory scanning : {Scanning_CompletionTime}
            Directory scanned                    : {NameOfDirectoryScanned}
            Total number of files scanned        : {TotalNumberOfFilesScanned}
            Total duplicate files found          : {TotalNumberOfDuplicateFilesFound}\n
            Total duplicate files deleted        : {TotalDeleted}

            Please find the detailed log file attached to this email.

            Regards,
            PS Automation System
            """
    
    msg = EmailMessage()

    current_datetime = datetime.datetime.now()
    
    timestamp = current_datetime.strftime("%d_%m_%Y_%H_%M_%S")

    msg["From"] = SenderEmail
    msg["To"] = ReceiverEmail
    msg["Subject"] = "Regarding duplicate file removal log" + timestamp

    msg.set_content(body)

    with open(destination_path, "r", encoding="utf-8") as file:
        file_data = file.read()
        file_name = f"{os.path.splitext(os.path.basename(file.name))[0]}.txt"

    msg.add_attachment(
        file_data,
        subtype="plain",
        filename=file_name
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
            smtp.login(SenderEmail, AppPassword)
            smtp.send_message(msg)
    except smtplib.SMTPAuthenticationError as Error:
        raise RuntimeError(
            "Gmail rejected the login. Check that GMAIL_SENDER_EMAIL matches the "
            "Google account that generated GMAIL_APP_PASSWORD."
        ) from Error
    except smtplib.SMTPServerDisconnected as Error:
        raise RuntimeError(
            "Gmail closed the SMTP connection. Check the App Password and network "
            "connection, then try again."
        ) from Error
    print("Email sent successfully.")

####################################################################################
#
#   Function Name : Main
#   Input         : Command line arguments
#   Description   : It controls the script
#   Date          : 19/07/2026
#   Author        : Himani Ramesh Salunkhe
#
####################################################################################

def main():
    try:
        if(len(sys.argv) == 2):
            if sys.argv[1] in ("--h", "--H", "-h", "--help"):
                print("Duplicate File Removal Automation")
                print("This script scans a directory, identifies duplicate files using checksums, deletes duplicate files, creates a log file, and sends the log file through email.")
                print("Usage: python DuplicateFileRemoval.py <DirectoryPath> <IntervalInMinutes> <ReceiverEmail>")
                print("See --u for additional usage information.")
            elif sys.argv[1] in ("--u", "-u", "--usage"):
                print("The script should support the following Usage option:")
                print("Usage: python DuplicateFileRemoval.py <AbsoluteDirectoryPath> <TimeIntervalInMinutes> <ReceiverEmailAddress>")
            else:
                print("Unable to proceed as arguments are not matching")
                print("Please use --h or --u flag for getting more details")
        elif(len(sys.argv) == 4):
            try:
                TimeInterval = int(sys.argv[2])
            except ValueError:
                print("Please enter a whole number for the time interval.")
                return

            if TimeInterval > 0:
                DirectoryName = sys.argv[1]
                if not os.path.exists(DirectoryName):
                    raise FileNotFoundError("The directory does not exist: " + DirectoryName)
                if not os.path.isdir(DirectoryName):
                    raise NotADirectoryError("The provided path is not a directory: " + DirectoryName)

                ReceiverEmail = Check_Email(sys.argv[3])
                if not ReceiverEmail:
                    raise ValueError("The receiver email address is invalid or its domain cannot receive mail.")
                Get_Mail_Credentials()
                schedule.every(TimeInterval).minutes.do(DeleteDuplicate, DirectoryName, ReceiverEmail)
                while True:
                    schedule.run_pending()
                    time.sleep(1)
            else:
                print("Please enter time interval in minutes and above 0 minutes")
        else:
            print("Usage: python DuplicateFileRemoval.py <DirectoryPath> <IntervalInMinutes> <ReceiverEmail>")

    except (FileNotFoundError, NotADirectoryError, RuntimeError, ValueError) as Error:
        print("Unable to run duplicate removal:", Error)

####################################################################################
#
#   Starter of the automation script
#
####################################################################################

if __name__ == "__main__":
    main()


# Env Setup Instructions:
# setx GMAIL_SENDER_EMAIL "your-account@gmail.com" && setx GMAIL_APP_PASSWORD "your-16-character-app-password"
# python DuplicateFileRemoval.py DirectoryPath 10 recipient@example.com