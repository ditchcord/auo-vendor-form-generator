from datetime import datetime

class Money:
    # Money('5.55', 4) --> '5.59' (self.dollars) or 559 (self.cents)
    def __init__(self, dollars: str, cents: int):
        # normalize dollars formatting
        self.dollars = dollars.strip('$')
        if '.' not in dollars:
            self.dollars = dollars + '.00'
        elif dollars[-1] == '.':
            self.dollars = dollars + '00'
        elif dollars[-2] == '.':
            self.dollars = dollars + '0'
        elif dollars[-3] == '.':
            self.dollars = dollars
        else:
            raise TypeError(f'Invalid Dollars Format: {dollars}')
        
        # convert to cents
        self.cents = int(self.dollars[:-3] + self.dollars[-2:])
        self.cents += cents # add cents

        # convert back to dollars
        ones = str(self.cents)[:-2]
        hundredths = str(self.cents)[-2:]

        if ones == '': ones = '0'
        self.dollars = ones + '.' + hundredths
    
class Address:
    def __init__(self, line1: str, line2: str, cityStateZip: str):
        self.line1 = line1
        self.line2 = line2
        self.cityStateZip = cityStateZip

class ServiceDate:
    def __init__(self, date: datetime, units: float):
        self.date = date
        self.units = units

class Vendor:
    def __init__(self, type: str, instrument: str, name: str, isCurrentStudent: bool, 
                       phone: str, email: str, address: Address, 
                       costPerUnit: Money, dates: list[ServiceDate], howManyDatesAlreadyInvoiced: int, paymentPrediction: Money):
        self.type = type
        self.instrument = instrument
        self.name = name
        self.isCurrentStudent = isCurrentStudent
        self.phone = phone
        self.email = email
        self.address = address
        self.costPerUnit = costPerUnit
        self.dates = dates
        self.howManyDatesAlreadyInvoiced = howManyDatesAlreadyInvoiced
        self.paymentPrediction = paymentPrediction

def main():
    pass

if __name__ == "__main__":
    main()

