import pandas as pd
import random
from datetime import datetime, timedelta
import os

# Set seed for reproducibility
random.seed(42)

categories = ['Food', 'Travel', 'Shopping', 'Bills', 'Others']

descriptions_map = {
    'Food': ['UberEats', 'McDonalds', 'Whole Foods', 'Starbucks', 'Dominos', 'Local Grocery', 'Sushi Restaurant', 'KFC'],
    'Travel': ['Uber', 'Lyft', 'Delta Airlines', 'Train Ticket', 'Bus Fare', 'Gas Station', 'Subway'],
    'Shopping': ['Amazon.com', 'Target', 'Walmart', 'Apple Store', 'Zara', 'Nike', 'H&M'],
    'Bills': ['Electricity Bill', 'Water Bill', 'Internet Provider', 'Netflix Subscription', 'Phone Bill', 'Gym Membership'],
    'Others': ['Pharmacy', 'Movie Theater', 'Gift Shop', 'ATM Withdrawal', 'Donation', 'Hardware Store']
}

data = []
start_date = datetime.now() - timedelta(days=90)

for _ in range(100):
    cat = random.choice(categories)
    desc = random.choice(descriptions_map[cat]) + f" #{random.randint(1000, 9999)}"
    # Generate an amount
    if cat == 'Bills':
        amount = round(random.uniform(20.0, 200.0), 2)
    elif cat == 'Travel':
        amount = round(random.uniform(5.0, 500.0), 2)
    elif cat == 'Shopping':
        amount = round(random.uniform(10.0, 300.0), 2)
    elif cat == 'Food':
        amount = round(random.uniform(5.0, 80.0), 2)
    else:
        amount = round(random.uniform(10.0, 100.0), 2)
        
    date = start_date + timedelta(days=random.randint(0, 90))
    
    data.append({
        'Date': date.strftime('%Y-%m-%d'),
        'Description': desc,
        'Amount': amount,
        'Category': cat
    })

df = pd.DataFrame(data)
df.sort_values(by='Date', inplace=True)
df.to_csv(os.path.join(os.path.dirname(__file__), 'sample_data.csv'), index=False)
print("sample_data.csv created successfully with 100 rows.")
