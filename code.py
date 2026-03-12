import os
import json
import hashlib

BASE_FOLDER = 'data'
os.makedirs(BASE_FOLDER, exist_ok=True)

users = {}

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
    
    if user in users:
        print('User already exists!')
        return

    password = input('New password: ')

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

def registers(user):
    wage = int(input('Type the wage: '))
    expenses = int(input('Type the total expenses: '))

    leftover = wage - expenses

    print(f'\nYour wage minus the monthly expenses result on a leftover of: R${leftover}.')

    file_path = os.path.join(BASE_FOLDER, user, "register.txt")

    with open(file_path, "a") as file:
        file.write('Wage: R$' + str(wage) + '\n')
        file.write('Expenses: R$' + str(expenses) + '\n')
        file.write('Leftover: R$' + str(leftover) + '\n')

    print(f"\nRegistered for {user} successfully!")

def show_registers(user):
    user_path = os.path.join(BASE_FOLDER, user, 'registry.txt')

    if os.path.exists(user_path):
        with open(user_path, 'r') as file:
            content = file.read()
            print('Here are your registers:')
            print('\n' + content)
    else:
        print('No registers found...')

def user_menu(user):
    while True:
        print(f'\n¨¨ USER MENU ({user}) ¨¨')
        print('-----------------------------')
        print('1 - Register wage and expenses')
        print('2 - Show register')
        print('3 - Logout')

        user_option = input('\nChoose: ')

        if user_option == '1':
            registers(user)
        elif user_option == '2':
            show_registers(user)
        elif user_option == '3':
            print('\nLogging out...')
            break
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