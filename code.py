import os
import json
import hashlib
from datetime import datetime

BASE_FOLDER = 'data'
os.makedirs(BASE_FOLDER, exist_ok=True)

users = {}
now = datetime.now()

def hash_gen(password):
    return hashlib.sha256(password.encode()).hexdigest()

def save_users():
    with open('users.json', 'w') as f:
        json.dump(users, f)
    
def load_users():
    global users
    try:
        with open('users.json', 'r') as f:
            users = json.load(f)
    except FileNotFoundError:
          users = {}

def register():
    user = input('New user: ')
    user = user.lower()
    
    if user in users:
        print('User already exists!')
        return

    password = input('New password: ')
    password_confirmation = input('Confirm password: ')

    if password != password_confirmation:
        print('Passwords do not match!')
        return
    else:
        print('Passwords match!')
        print('Registering...')
        print('Please wait...')

    users[user] = hash_gen(password)
    save_users()

    users_path = os.path.join(BASE_FOLDER, user)
    os.makedirs(users_path, exist_ok=True)

    print('\nUser successfully registered!')
    
def login():
    user = input('\nUser: ')
    password = input('Password: ')

    if user in users and users[user] == hash_gen(password):
        print('\nLogin successful!')
        user_menu(user)

    else:
        print('\nUser or password incorrect!')

def lable():
    print('How do you categorize your expense?')
    print('1 - Fixed')
    print('2 - Variable')
    print('3 - Investment')
    input('Choose: ')

def registers(user):

    print('1 - Register wage')
    print('2 - Register expenses')
    option = input('Choose: ')

    if option == '1':
        wage = int(input('Type the wage: '))
        expenses = 0
    if option == '2':
        expenses = int(input('Type the expense: '))
        wage = 0
    
        lable()
    
        print('Are there any more expenses?')
        print('1 - Yes')
        print('2 - No')
        option = input('Choose: ')

        while option == '1':
            expenses += int(input('Type the expense: '))
            lable()
            
            print('Are there any more expenses?')
            print('1 - Yes')
            print('2 - No')
            option = input('Choose: ')
            
            if option == '2': 
                print('Registering...')
        
    leftover = wage - expenses

    print(f'\nYour wage minus the monthly expenses result on a leftover of: R${leftover}.')

    file_path = os.path.join(BASE_FOLDER, user, "register.txt")

    with open(file_path, "a") as file:
        file.write(f'{now.strftime("%c")}\n')
        file.write(f'Wage: R$ {str(wage)}\n')
        file.write(f'Expenses: R$ {str(expenses)}\n')
        file.write(f'Leftover: R$ {str(leftover)}\n')
        file.write('-------------------------------\n')

    print(f"\nRegistered for {user} successfully!")

def delete_register(user):
    print('Wich number do you want to delete?')
    num = int(input('Choose: '))

    file_path = os.path.join(BASE_FOLDER, user, "register.txt")

    with open(file_path, "r") as file:
        lines = file.readlines()

    if 1 <= num <= len(lines):
        del lines[num - 1]
        with open(file_path, "w") as file:
            file.writelines(lines)
        print(f"Register {num} deleted successfully!")

    else:
        print("Invalid number!")

def edit_register(user):
    print('Wich number do you want to edit?')
    num = int(input('Choose: '))

    file_path = os.path.join(BASE_FOLDER, user, "register.txt")

    with open(file_path, "r") as file:
        lines = file.readlines()

    if 1 <= num <= len(lines):
        new_content = input("Enter the new content: ")
        lines[num - 1] = new_content + "\n"
        with open(file_path, "w") as file:
            file.writelines(lines)

        print(f"Register {num} edited successfully!")

    else:
        print("Invalid number!")

def show_registers(user):
    user_path = os.path.join(BASE_FOLDER, user, 'register.txt')
    
    if os.path.exists(user_path):
        with open(user_path, 'r') as file:
            content = file.read()
            print('Here are your registers:')
            for index, line in enumerate(content.splitlines()):
                print(f'{index + 1} - {line}')
    else:
        print('No registers found...')

def user_menu(user):
    while True:
        print(f'\n¨¨ USER MENU ({user}) ¨¨')
        print('-----------------------------')
        print('1 - Register wage and expenses')
        print('2 - Show register')
        print('3 - Logout')
        print('4 - Delete register')
        print('5 - Edit register')

        user_option = input('\nChoose: ')

        if user_option == '1':
            registers(user)
        elif user_option == '2':
            show_registers(user)
        elif user_option == '3':
            print('\nLogging out...')
            break
        elif user_option == '4':
            delete_register(user)
        elif user_option == '5':
            edit_register(user)
        else:
            print('Invalid option.')

load_users()

while True:
    print('\n¨¨ FINANCE RECORD ¨¨')
    print('---------------------------')
    print('1 - Register')
    print('2 - Login')
    print('3 - Logout')

    option = input('\nChoose an option: ')

    if option == '1':
        register()
    elif option == '2':
        login()
    elif option == '3':
        exit('\nThank you for using our program!')
    else:
        print('Invalid option!')