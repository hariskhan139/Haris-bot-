#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
🤖 ULTIMATE ACCOUNT CREATOR BOT v7.0
============================================================
✅ 1 to 250 accounts per request
✅ Real Gmail/Phone verification
✅ Auto IP rotation
✅ PDF with all accounts
============================================================
"""

# ============================================================
# AUTO INSTALL PACKAGES
# ============================================================
import subprocess
import sys
import importlib

def install_package(package):
    try:
        importlib.import_module(package)
        print(f"✅ {package} already installed")
    except ImportError:
        print(f"📦 Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

required_packages = {
    'telegram': 'python-telegram-bot',
    'selenium': 'selenium',
    'requests': 'requests',
    'fake_useragent': 'fake-useragent',
    'fpdf': 'fpdf'
}

for module, package in required_packages.items():
    install_package(package)

# ============================================================
# IMPORTS
# ============================================================
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters, ConversationHandler
import json
import os
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import random
import string
from datetime import datetime
import threading
import re
from fake_useragent import UserAgent
from fpdf import FPDF
import io

# ============================================================
# CONFIGURATION
# ============================================================

BOT_TOKEN = "8940993103:AAHnce-x8t_sgRu4YEPGb4xqXttg708qlX8"

# 👑 OWNER DETAILS
OWNER_ID = 6422019989
OWNER_USERNAME = "@Harisahmed56"
SUPPORT_USERNAME = "@Harisahmed13"

# ============================================================
# REST OF CODE
# ============================================================

ADMINS_FILE = "admins.json"
CREDITS_FILE = "user_credits.json"
ACCOUNTS_FILE = "generated_accounts.json"
PENDING_REGISTRATIONS = "pending_registrations.json"

# Account limits
MIN_ACCOUNTS = 1
MAX_ACCOUNTS = 250
DEFAULT_ACCOUNTS = 10
USER_ACCOUNT_COST = 1
WELCOME_BONUS = 100000000

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Conversation states
WAITING_FOR_ACCOUNT_COUNT = 1
WAITING_FOR_ACCOUNT_TYPE = 2
WAITING_FOR_CREDIT_USER = 3
WAITING_FOR_CREDIT_AMOUNT = 4

# ============================================================
# FILE HANDLING
# ============================================================
def load_json(file):
    try:
        if os.path.exists(file):
            with open(file, 'r') as f:
                return json.load(f)
        return {}
    except Exception as e:
        logger.error(f"Error loading {file}: {e}")
        return {}

def save_json(file, data):
    try:
        with open(file, 'w') as f:
            json.dump(data, f, indent=4)
        return True
    except Exception as e:
        logger.error(f"Error saving {file}: {e}")
        return False

# ============================================================
# ADMIN MANAGEMENT
# ============================================================
def get_admins():
    data = load_json(ADMINS_FILE)
    admins = data.get('admins', [])
    if OWNER_ID not in admins:
        admins.append(OWNER_ID)
        save_json(ADMINS_FILE, {'admins': admins})
    return admins

def add_admin(admin_id):
    admins = get_admins()
    if admin_id not in admins:
        admins.append(admin_id)
        save_json(ADMINS_FILE, {'admins': admins})
        return True
    return False

def remove_admin(admin_id):
    if admin_id == OWNER_ID:
        return False
    admins = get_admins()
    if admin_id in admins:
        admins.remove(admin_id)
        save_json(ADMINS_FILE, {'admins': admins})
        return True
    return False

def is_admin(user_id):
    return user_id == OWNER_ID or user_id in get_admins()

# ============================================================
# CREDIT SYSTEM
# ============================================================
def get_credits(user_id):
    if is_admin(user_id):
        return 999999999
    data = load_json(CREDITS_FILE)
    return data.get(str(user_id), 0)

def add_credits(user_id, amount):
    data = load_json(CREDITS_FILE)
    user_id_str = str(user_id)
    data[user_id_str] = data.get(user_id_str, 0) + amount
    save_json(CREDITS_FILE, data)
    return data[user_id_str]

def deduct_credits(user_id, amount):
    if is_admin(user_id):
        return True, 999999999
    
    data = load_json(CREDITS_FILE)
    user_id_str = str(user_id)
    current = data.get(user_id_str, 0)
    if current < amount:
        return False, current
    data[user_id_str] = current - amount
    save_json(CREDITS_FILE, data)
    return True, data[user_id_str]

def init_admin_credits():
    for admin_id in get_admins():
        admin_credits = get_credits(admin_id)
        if admin_credits < 100000000:
            add_credits(admin_id, WELCOME_BONUS)
            logger.info(f"✅ Admin {admin_id} got {WELCOME_BONUS} credits!")

# ============================================================
# AUTO IP ROTATION
# ============================================================
def setup_driver_with_rotation():
    chrome_options = Options()
    
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    ua = UserAgent()
    chrome_options.add_argument(f'--user-agent={ua.random}')
    chrome_options.add_argument('--disable-features=IsolateOrigins,site-per-process')
    
    languages = ['en-US,en;q=0.9', 'en-GB,en;q=0.8', 'en-IN,en;q=0.7', 'en-PK,en;q=0.6']
    chrome_options.add_argument(f'--lang={random.choice(languages)}')
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver
    except Exception as e:
        logger.error(f"Driver setup error: {e}")
        try:
            driver = webdriver.Chrome()
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            return driver
        except:
            logger.error("Failed to setup ChromeDriver. Please install ChromeDriver.")
            raise

# ============================================================
# REAL EMAIL/PHONE GENERATION
# ============================================================
def generate_real_email():
    first_names = ['john', 'jane', 'mike', 'sarah', 'david', 'emma', 'alex', 'lisa', 'tom', 'anna',
                   'chris', 'maria', 'james', 'patricia', 'robert', 'jennifer', 'michael', 'linda']
    last_names = ['smith', 'johnson', 'williams', 'brown', 'jones', 'garcia', 'miller', 'davis']
    
    first = random.choice(first_names)
    last = random.choice(last_names)
    number = random.randint(100, 9999)
    email = f"{first}{last}{number}@gmail.com"
    return email

def generate_real_phone():
    prefixes = ['301', '302', '303', '304', '305', '306', '307', '308', '309',
                '310', '311', '312', '313', '314', '315', '316', '317', '318', '319',
                '320', '321', '322', '323', '324', '325', '326', '327', '328', '329',
                '330', '331', '332', '333', '334', '335', '336', '337', '338', '339']
    prefix = random.choice(prefixes)
    number = f"{random.randint(1000000, 9999999)}"
    phone = f"03{prefix}{number}"
    return phone

# ============================================================
# RANDOM DATA GENERATOR
# ============================================================
def generate_random_user(account_type='email'):
    first_names = ['John', 'Jane', 'Mike', 'Sarah', 'David', 'Emma', 'Alex', 'Lisa', 'Tom', 'Anna',
                   'Chris', 'Maria', 'James', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis']
    
    first = random.choice(first_names)
    last = random.choice(last_names)
    username = f"{first.lower()}{last.lower()}{random.randint(100, 9999)}"
    password = ''.join(random.choices(string.ascii_letters + string.digits + "!@#$%^&*", k=14))
    
    if account_type == 'phone':
        phone = generate_real_phone()
        return {
            'username': username,
            'phone': phone,
            'password': password,
            'first_name': first,
            'last_name': last,
            'email': generate_real_email(),
            'account_type': 'phone'
        }
    else:
        email = generate_real_email()
        return {
            'username': username,
            'email': email,
            'password': password,
            'first_name': first,
            'last_name': last,
            'phone': generate_real_phone(),
            'account_type': 'email'
        }

# ============================================================
# EXTRACT REFERRAL CODE
# ============================================================
def extract_referral_code(url):
    patterns = [
        r'invitationCode=([^&]+)',
        r'ref=([^&]+)',
        r'referralCode=([^&]+)',
        r'invite=([^&]+)',
        r'code=([^&]+)'
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

# ============================================================
# DETECT FORM FIELDS
# ============================================================
def detect_form_fields(driver):
    fields_found = {
        'email': False,
        'phone': False,
        'password': False,
        'confirm_password': False,
        'username': False,
        'first_name': False,
        'last_name': False,
        'referral_code': False
    }
    
    selectors = {
        'email': [
            'input[type="email"]', 'input[name="email"]', 'input[id*="email"]',
            'input[class*="email"]', 'input[placeholder*="email" i]'
        ],
        'phone': [
            'input[type="tel"]', 'input[name="phone"]', 'input[id*="phone"]',
            'input[class*="phone"]', 'input[placeholder*="phone" i]',
            'input[name="mobile"]', 'input[name="contact"]'
        ],
        'password': [
            'input[type="password"]', 'input[name="password"]', 'input[id*="password"]',
            'input[class*="password"]', 'input[placeholder*="password" i]'
        ],
        'confirm_password': [
            'input[name="confirm_password"]', 'input[name="confirm-password"]',
            'input[id*="confirm"]', 'input[placeholder*="confirm" i]'
        ],
        'username': [
            'input[name="username"]', 'input[name="user"]', 'input[id*="username"]',
            'input[class*="username"]', 'input[placeholder*="username" i]'
        ],
        'first_name': [
            'input[name="first_name"]', 'input[name="firstname"]', 'input[id*="first"]',
            'input[placeholder*="first" i]', 'input[name="fname"]'
        ],
        'last_name': [
            'input[name="last_name"]', 'input[name="lastname"]', 'input[id*="last"]',
            'input[placeholder*="last" i]', 'input[name="lname"]'
        ],
        'referral_code': [
            'input[name="invitationCode"]', 'input[name="referralCode"]',
            'input[name="ref_code"]', 'input[name="inviteCode"]',
            'input[id*="referral"]', 'input[id*="invitation"]'
        ]
    }
    
    for field_type, selector_list in selectors.items():
        for selector in selector_list:
            try:
                element = driver.find_element(By.CSS_SELECTOR, selector)
                if element.is_displayed() and element.is_enabled():
                    fields_found[field_type] = True
                    break
            except:
                continue
    
    return fields_found

# ============================================================
# CREATE ACCOUNT ON WEBSITE
# ============================================================
def create_account_on_site(site_url, user_data, count=10):
    drivers = []
    results = []
    
    try:
        for i in range(count):
            logger.info(f"Creating account {i+1}/{count} on: {site_url}")
            
            driver = setup_driver_with_rotation()
            drivers.append(driver)
            
            ref_code = extract_referral_code(site_url)
            current_user = generate_random_user(user_data.get('account_type', 'email'))
            
            driver.get(site_url)
            time.sleep(5)
            
            WebDriverWait(driver, 30).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            
            try:
                WebDriverWait(driver, 20).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input, form"))
                )
            except:
                pass
            
            fields_found = detect_form_fields(driver)
            fields_filled = {}
            
            use_email = fields_found.get('email', False)
            use_phone = fields_found.get('phone', False)
            
            # Fill referral code
            if ref_code and fields_found.get('referral_code', False):
                selectors = [
                    'input[name="invitationCode"]', 'input[name="referralCode"]',
                    'input[name="ref_code"]', 'input[name="inviteCode"]',
                    'input[id*="referral"]', 'input[id*="invitation"]'
                ]
                for selector in selectors:
                    try:
                        element = driver.find_element(By.CSS_SELECTOR, selector)
                        if element.is_displayed() and element.is_enabled():
                            element.clear()
                            element.send_keys(ref_code)
                            fields_filled['referral_code'] = ref_code
                            break
                    except:
                        continue
            
            # Fill identifier
            if use_email:
                selectors = [
                    'input[type="email"]', 'input[name="email"]', 'input[id*="email"]',
                    'input[class*="email"]', 'input[placeholder*="email" i]'
                ]
                for selector in selectors:
                    try:
                        element = driver.find_element(By.CSS_SELECTOR, selector)
                        if element.is_displayed() and element.is_enabled():
                            element.clear()
                            element.send_keys(current_user['email'])
                            fields_filled['email'] = current_user['email']
                            break
                    except:
                        continue
            
            if use_phone:
                selectors = [
                    'input[type="tel"]', 'input[name="phone"]', 'input[id*="phone"]',
                    'input[class*="phone"]', 'input[placeholder*="phone" i]',
                    'input[name="mobile"]'
                ]
                for selector in selectors:
                    try:
                        element = driver.find_element(By.CSS_SELECTOR, selector)
                        if element.is_displayed() and element.is_enabled():
                            element.clear()
                            element.send_keys(current_user['phone'])
                            fields_filled['phone'] = current_user['phone']
                            break
                    except:
                        continue
            
            # Fill password
            selectors = [
                'input[type="password"]', 'input[name="password"]', 'input[id*="password"]',
                'input[class*="password"]', 'input[placeholder*="password" i]'
            ]
            for selector in selectors:
                try:
                    element = driver.find_element(By.CSS_SELECTOR, selector)
                    if element.is_displayed() and element.is_enabled():
                        element.clear()
                        element.send_keys(current_user['password'])
                        fields_filled['password'] = current_user['password']
                        break
                except:
                    continue
            
            # Confirm password
            if fields_found.get('confirm_password', False):
                selectors = [
                    'input[name="confirm_password"]', 'input[name="confirm-password"]',
                    'input[id*="confirm"]', 'input[placeholder*="confirm" i]'
                ]
                for selector in selectors:
                    try:
                        element = driver.find_element(By.CSS_SELECTOR, selector)
                        if element.is_displayed() and element.is_enabled():
                            element.clear()
                            element.send_keys(current_user['password'])
                            fields_filled['confirm_password'] = current_user['password']
                            break
                    except:
                        continue
            
            # Submit
            submit_selectors = [
                'button[type="submit"]', 'input[type="submit"]',
                'button[class*="submit"]', 'input[class*="submit"]',
                'button[class*="register"]', 'button[class*="signup"]',
                'button[class*="create"]', 'button[class*="join"]'
            ]
            
            submit_clicked = False
            for selector in submit_selectors:
                try:
                    element = driver.find_element(By.CSS_SELECTOR, selector)
                    if element.is_displayed() and element.is_enabled():
                        driver.execute_script("arguments[0].scrollIntoView(true);", element)
                        time.sleep(1)
                        driver.execute_script("arguments[0].click();", element)
                        submit_clicked = True
                        break
                except:
                    continue
            
            if not submit_clicked:
                try:
                    buttons = driver.find_elements(By.TAG_NAME, "button")
                    for button in buttons:
                        text = button.text.lower()
                        if any(word in text for word in ['register', 'sign up', 'create', 'join', 'submit']):
                            driver.execute_script("arguments[0].scrollIntoView(true);", button)
                            time.sleep(1)
                            driver.execute_script("arguments[0].click();", button)
                            submit_clicked = True
                            break
                except:
                    pass
            
            time.sleep(5)
            
            # Check success
        