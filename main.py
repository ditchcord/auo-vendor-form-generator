#
# J Wells - wellsjason543 at gmail dot com - jwellsuhhuh (Discord)
#

from datetime import datetime
import os # for folder creation
from os.path import isfile
import csv

# pip install python-docx
from docx import Document

# local dependencies
from helpers.money import Money
from helpers.cmu_cpcs_utils import prettyPrint

class Vendor:
    def __init__(self, vendorData: list):
        # check for completeness
        if '' in vendorData[:7] or '' in vendorData[8:11]:
            self.isComplete = False
            if vendorData[2] != '':
                print(f'Incomplete vendor data for {vendorData[2]}')
            return
        self.isComplete = True
        
        self.role: str = vendorData[0]
        self.instrument: str = vendorData[1]
        self.payeeName: str = vendorData[2]
        self.isCurrentStudent: str = vendorData[3]
        self.phone: str = vendorData[4]
        self.email: str = vendorData[5]
        self.addressLine1: str = vendorData[6]
        self.addressLine2: str = vendorData[7]
        self.citySTZip: str = vendorData[8]
        self.unitCost: Money = Money(vendorData[9])
        self.unitEstimate: str = vendorData[10]
        
    def __str__(self):
        return (f'{self.role} {self.instrument} {self.payeeName} {self.isCurrentStudent} {self.phone} {self.email} {self.addressLine1} {self.addressLine2} {self.citySTZip} {self.unitCost} {self.unitEstimate}')

class InvoiceEntry:
    def __init__(self, invoiceEntryData):
        if '' in invoiceEntryData[:3]:
            self.isComplete = False
            if invoiceEntryData[2] != '':
                print(f'Incomplete invoice entry data')
            return
        self.isComplete = True

        self.serviceDate: str = invoiceEntryData[0]
        self.units: str = invoiceEntryData[1]
        self.payeeName: str = invoiceEntryData[2]

    def __str__(self):
        return (f'{self.serviceDate} {self.units} {self.payeeName}')

def getFilename(prompt: str) -> str:
    while True:
        filename = input(f'\n{prompt}')
        print()

        if not filename.endswith('.txt'): filename += '.txt'
        if not filename.startswith('private/'): filename = 'private/' + filename

        filename = f'{filename}'
        if not isfile(filename):
            print("Invalid file name. File must be in 'private' folder.")
            continue
        
        return filename

def vendorInfo2dListToVendorList(vendorInfo2dList: list[list]) -> list[Vendor]:
    vendorInfo2dList = vendorInfo2dList[2:] # remove header rows

    vendorList = []
    for vendorData in vendorInfo2dList:
        vendor = Vendor(vendorData)

        # discard vendor if any information is missing
        if vendor.isComplete:
            vendorList.append(vendor)

    return vendorList

def invoiceEntries2dListToInvoiceEntriesList(invoice2dList: list[list]) -> list[InvoiceEntry]:
    invoice2dList = invoice2dList[1:] # remove header row
    
    invoiceEntriesList: list[InvoiceEntry] = []
    for invoiceEntryData in invoice2dList:
        invoiceEntriesList.append(InvoiceEntry(invoiceEntryData))

    return invoiceEntriesList

def getCurrentFY() -> str: # eg. 'FY26'
    todayDate = datetime.today()
    
    currentFY = todayDate.year
    if 8 <= todayDate.month:
        currentFY += 1
    
    currentFY %= 100 # keep last 2 digits only

    return f'FY{currentFY}'

def generateTextReplacementDict(vendor: Vendor, currentFY: str, textReplacementDicts: list[dict], isGiftAccount: bool) -> dict:

    # move CITY, ST ZIP to ADDRESS LINE2 if ADDRESS LINE2 is empty
    if vendor.addressLine2 == '':
        addressLine2 = vendor.citySTZip
        citySTZip = ''
    else: 
        addressLine2 = vendor.addressLine2
        citySTZip = vendor.citySTZip
    
    textReplacementDict: dict = {
        '[FY??]' : currentFY,
        '[TODAY DATE YYYY/MM/DD]' : datetime.today().strftime('%Y/%m/%d'),

        '[COACH/GUEST]' : vendor.role,
        '[COACHING?]' : 'coaching' if vendor.role == 'Coach' else '',
        '[GUEST PERFORMER?]' : 'guest musician' if vendor.role == 'Guest' else '',

        '[INSTRUMENT]' : vendor.instrument,
        '[PAYEE NAME]' : vendor.payeeName,
        '[PHONE]' : vendor.phone,
        '[EMAIL]' : vendor.email,
        '[ADDRESS LINE 1]' : vendor.addressLine1,
        '[ADDRESS LINE 2]' : addressLine2,
        '[CITY, ST ZIP]' : citySTZip,

        'unitCost' : vendor.unitCost.inDollars,
        '[UNIT ESTIMATE]' : vendor.unitEstimate,
        '[FY COST ESTIMATE]' : '$' + str(vendor.unitCost * int(vendor.unitEstimate)),
        '[AGENCY FY COST ESTIMATE]' : '$' + str(vendor.unitCost * int(vendor.unitEstimate)) if not isGiftAccount else 'N/A',
        '[GIFT FY COST ESTIMATE]' : '$' + str(vendor.unitCost * int(vendor.unitEstimate)) if isGiftAccount else 'N/A',

        '[LINE ITEM IF AGENCY]' : 'HONORARIUMS: STUDENT' if not isGiftAccount else 'N/A',
        '[CURRENT STUDENT?]' : vendor.isCurrentStudent,

        '[INVOICE NO.]' : '0' # increments when an invoice is made
    }

    textReplacementDicts.append(textReplacementDict) # cache dicts for each vendor
    return textReplacementDict

def augmentTextReplacementDict(textReplacementDict: dict, invoiceEntry: InvoiceEntry, isGiftAccount: bool):
    # adds textReplacements needed for the invoice doc and increments the invoice no.
    textReplacementDict['[SERVICE DATE YYYY/MM/DD]'] = invoiceEntry.serviceDate
    textReplacementDict['[UNITS]'] = invoiceEntry.units
    textReplacementDict['[TOTAL COST]'] = '$' + str(Money(textReplacementDict['unitCost']) * float(invoiceEntry.units))
    textReplacementDict['[ACCOUNT]'] = 'GIFT' if isGiftAccount else 'AGENCY'
    textReplacementDict['[INVOICE NO.]'] = str(int(textReplacementDict['[INVOICE NO.]']) + 1) # increment and keep as string

def generatePaymentRequestForm(vendor: Vendor, currentFY: str, folderPath: str, textReplacementDicts: list[dict], isGiftAccount: bool):
    textReplacementDict = generateTextReplacementDict(vendor, currentFY, textReplacementDicts, isGiftAccount)
    
    # make file
    doc = Document('docTemplates/Payment Request Form Template.docx')
    for paragraph in doc.paragraphs:
        for key, value in textReplacementDict.items():
            if key in paragraph.text:
                for run in paragraph.runs:
                    run.text = run.text.replace(key, value)

    # create folder for this vendor if it doesn't exist
    vendorFolderPath = f'{folderPath}/{vendor.payeeName}'
    os.makedirs(vendorFolderPath, exist_ok=True)

    # export file
    filename = f'{vendor.payeeName} {currentFY} Payment Request Form'
    doc.save(f'{vendorFolderPath}/{filename}.docx')

def findCachedTextReplacementDict(payeeName: str, textReplacementDicts: list[dict]) -> dict | None:
    for dict in textReplacementDicts:
        if dict['[PAYEE NAME]'] == payeeName:
            return dict
    return None # payee not found (payee information not filled out completely)


def generateInvoice(vendor: Vendor, currentFY: str, folderPath: str, textReplacementDict: dict):
    # make file
    doc = Document('docTemplates/Invoice Template.docx')
    for paragraph in doc.paragraphs:
        for key, value in textReplacementDict.items():
            if key in paragraph.text:
                for run in paragraph.runs:
                    run.text = run.text.replace(key, value)

    # export file
    filename = f"{vendor.payeeName}/{vendor.payeeName} {currentFY} Invoice {textReplacementDict['[INVOICE NO.]']}"
    doc.save(f'{folderPath}/{filename}.docx')

# creates /private/[dateTimeNow] folder and returns folder path
def createFolderInPrivate() -> str:
    dateTimeNow = datetime.today().strftime('%Y-%m-%d %H;%M;%S')
    path = f'private/{dateTimeNow}'
    os.makedirs(path)
    return path

def main():
    # Process vendor info
    vendorInfoFilename = getFilename('Vendor Info Filename: ')
    with open(vendorInfoFilename) as file:
        vendorInfo2dList: list[list] = list(csv.reader(file, delimiter='\t'))
    
    vendorList = vendorInfo2dListToVendorList(vendorInfo2dList)

    # What account to charge? Gift/Agency
    print()
    isGiftAccount = input('AGENCY? [leave blank] or GIFT? [type any key]: ')
    isGiftAccount: bool = True if isGiftAccount != '' else False
    
    # get current FY, make folder
    currentFY = getCurrentFY()
    folderPath = createFolderInPrivate()

    # Generate payment request forms (each put in a folder with the vendor's name) 
    textReplacementDicts: list[dict] = [] # cache a list of every text replacement dict created
    for vendor in vendorList:
        generatePaymentRequestForm(vendor, currentFY, folderPath, textReplacementDicts, isGiftAccount)

    # Process invoice entries info
    invoiceEntriesFilename = getFilename('Invoice Entries Filename: ')
    with open(invoiceEntriesFilename) as file:
        invoiceEntries2dList: list[list] = list(csv.reader(file, delimiter='\t'))

    invoiceEntriesList = invoiceEntries2dListToInvoiceEntriesList(invoiceEntries2dList)

    # Generate invoices
    for invoiceEntry in invoiceEntriesList:
        if not invoiceEntry.isComplete:
            continue
        # find matching text replacement dict
        textReplacementDict = findCachedTextReplacementDict(invoiceEntry.payeeName, textReplacementDicts)
        if textReplacementDict is None:
            print(f"Can't make invoice for {invoiceEntry.payeeName} as vendor data is incomplete.")
            continue

        # adds textReplacements needed for the invoice doc and increments the invoice no.
        augmentTextReplacementDict(textReplacementDict, invoiceEntry, isGiftAccount)

        # find matching Vendor in vendorList
        payeeName = textReplacementDict['[PAYEE NAME]']
        for iterVendor in vendorList:
            if iterVendor.payeeName == payeeName:
                vendor = iterVendor
        # generate
        generateInvoice(vendor, currentFY, folderPath, textReplacementDict)

if __name__ == "__main__":
    main()

        