from datetime import datetime
from os.path import isfile
import csv
import re

from money import Money

class Address:
    def __init__(self, addressData: list):
        self.addressData = addressData
        self.line1 = addressData[0]
        self.line2 = addressData[1]
        self.cityStateZip = addressData[2]

    def __repr__(self):
        return f'Address({self.addressData})'

class ServiceDate:
    def __init__(self, rawServiceDate: str):
        # purge spaces
        self.rawServiceDate = rawServiceDate.replace(' ', '')
        
        rawDate, rawUnits = rawServiceDate.split('(')
        
        # get date
        year, month, day = rawDate.split('/')
        self.date = datetime(int(year),int(month),int(day))

        # get units
        self.units = float(re.sub(r'[^0-9.]', '', rawUnits)) # remove all chars except numbers and decimal
    
    def __repr__(self):
        return f'ServiceDate({self.rawServiceDate})'

class Vendor:
    def __init__(self, vendorData: list):
        self.type: str = vendorData[0].lower()
        self.instrument: str = vendorData[1]
        self.name: str = vendorData[2]
        self.isCurrentStudent: bool = True if vendorData[3] == 'y' else False
        self.phone: str = vendorData[4]
        self.email: str = vendorData[5]
        self.address = Address(vendorData[6:9])
        self.costPerUnit = Money(vendorData[9])
        self.paymentPrediction = Money(vendorData[12])

        # service dates
        noOfDatesToSkip = int(vendorData[11])
        rawServiceDates: list[str] = vendorData[10].split(',')
        self.serviceDates: list[ServiceDate] = []
        for rawServiceDate in rawServiceDates[noOfDatesToSkip:]:
            self.serviceDates.append(ServiceDate(rawServiceDate))

def getFilename() -> str:
    while True:
        filename = input('\nVendor Data Filename: ')
        print()

        if not filename.endswith('.txt'): filename += '.txt'
        if not isfile(filename):
            # try searching private folder
            filename = f'private/{filename}'
            if not isfile(filename):
                print('Invalid file name')
                continue
        
        return filename 

def main():
    filename = getFilename()
    with open(filename) as file:
        allData: list[list] = list(csv.reader(file, delimiter='\t'))
    
    vendors = []
    for vendor in allData:
        vendors.append(Vendor(vendor))

if __name__ == "__main__":
    main()