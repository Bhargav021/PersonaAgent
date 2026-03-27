import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# --- CONFIGURATION ---
FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSfXzrI25txtXspq-RSLUWuAmvBjvdzfTNIzqhQ69_2F2PKSPw/viewform"
TOTAL_RESPONSES_NEEDED = 45

MALE_NAMES = [
    "Arjun Patel", "Aditya Shah", "Ishaan Mehta", "Vihaan Desai", "Pranav Trivedi",
    "Sai Bhatt", "Kabir Joshi", "Rohan Amin", "Aarav Vyas", "Karan Modi",
    "Rahul Pandya", "Siddharth Parmar", "Dev Solanki", "Aniket Thakkar", "Harsh Gandhi",
    "Yash Choksi", "Manav Zaveri", "Nikhil Kothari", "Varun Dave", "Tanish Brahmbhatt",
    "Shivam Bhavsar", "Aryan Panchal", "Dhruv Gohil", "Kunal Makwana", "Ritvik Vasava"
]

FEMALE_NAMES = [
    "Ananya Patel", "Saanvi Shah", "Diya Mehta", "Myra Desai", "Ishani Trivedi",
    "Aavya Bhatt", "Pari Joshi", "Aarohi Amin", "Kavya Vyas", "Riya Modi",
    "Shruti Pandya", "Meera Parmar", "Nisha Solanki", "Pooja Thakkar", "Simran Gandhi",
    "Tanvi Choksi", "Neha Zaveri", "Aditi Kothari", "Sneha Dave", "Trisha Brahmbhatt",
    "Lavanya Bhavsar", "Ira Panchal", "Suhani Gohil", "Bhavya Makwana", "Rashmi Vasava"
]

def get_paperboat_persona():
    """Generates a persona mapping exactly to the form's specific radio options."""
    gender = "Male" if random.random() < 0.49 else "Female"
    
    # Safety check: if one list runs empty, force switch to the other gender
    if gender == "Male" and not MALE_NAMES:
        gender = "Female"
    elif gender == "Female" and not FEMALE_NAMES:
        gender = "Male"
        
    # Pop a random name from the list so it is never used again
    if gender == "Male":
        name_index = random.randint(0, len(MALE_NAMES) - 1)
        name = MALE_NAMES.pop(name_index)
    else:
        name_index = random.randint(0, len(FEMALE_NAMES) - 1)
        name = FEMALE_NAMES.pop(name_index)
    
    age_group = random.choices(
        ["18-25", "26-35", "36-45", "Above 45"], 
        weights=[0.40, 0.25, 0.20, 0.15], k=1
    )[0]
    
    if age_group == "18-25":
        trait = "Gen-Z (Novelty Seeker)"
        frequency = random.choices(["Rarely", "Occasionally", "Frequently"], weights=[0.2, 0.6, 0.2], k=1)[0]
        likert_weights = [0.10, 0.15, 0.40, 0.25, 0.10] 
        
    elif age_group == "26-35":
        trait = "Young Professional (Core Fan)"
        frequency = random.choices(["Occasionally", "Frequently", "Very Frequently"], weights=[0.2, 0.5, 0.3], k=1)[0]
        likert_weights = [0.02, 0.03, 0.10, 0.45, 0.40] 
        
    elif age_group == "36-45":
        trait = "Parent (Trust & Health)"
        frequency = random.choices(["Occasionally", "Frequently"], weights=[0.5, 0.5], k=1)[0]
        likert_weights = [0.05, 0.10, 0.25, 0.45, 0.15] 
        
    else: 
        trait = "Senior (The Critic)"
        frequency = random.choices(["Never", "Rarely", "Occasionally"], weights=[0.2, 0.5, 0.3], k=1)[0]
        likert_weights = [0.20, 0.30, 0.30, 0.15, 0.05] 
        
    return {
        "name": name, 
        "gender": gender, 
        "age_group": age_group, 
        "frequency": frequency,
        "likert_weights": likert_weights, 
        "trait": trait
    }

def click_radio_by_text(driver, container, target_text):
    """Finds and clicks a radio button using the data-value attribute to ensure accurate selection."""
    try:
        # Primary method: find the radio container by its data-value
        radios = container.find_elements(By.CSS_SELECTOR, "div[role='radio']")
        for radio in radios:
            data_value = radio.get_attribute("data-value")
            if data_value and data_value.strip().lower() == target_text.strip().lower():
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", radio)
                time.sleep(0.2)
                driver.execute_script("arguments[0].click();", radio)
                time.sleep(random.uniform(0.3, 0.8))
                return True
                
        # Fallback method: if data-value isn't found, try the text labels like before
        labels = container.find_elements(By.CSS_SELECTOR, ".docssharedWizToggleLabeledLabelText")
        for label in labels:
            if target_text.lower() == label.text.strip().lower():
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", label)
                time.sleep(0.2)
                driver.execute_script("arguments[0].click();", label)
                time.sleep(random.uniform(0.3, 0.8))
                return True
                
    except Exception as e:
        print(f"Error clicking radio '{target_text}': {e}")
    
    return False

def fill_form():
    persona = get_paperboat_persona()
    options = webdriver.ChromeOptions()
    
    # --- Headless Configuration ---
    options.add_argument("--headless=new") 
    options.add_argument("--window-size=1920,1080") # Ensures elements render properly in headless mode
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    try:
        driver.get(FORM_URL)
        time.sleep(3) 

        questions = driver.find_elements(By.CLASS_NAME, "Qr7Oae")
        
        if len(questions) < 5:
            print("Form didn't load properly or structure changed.")
            return

        # --- BLOCK 0: Name (Text Input) ---
        name_input = questions[0].find_element(By.CSS_SELECTOR, "input[type='text']")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", name_input)
        name_input.click()
        name_input.send_keys(persona["name"])
        time.sleep(0.5)

        # --- BLOCK 1: Age Group (Radio) ---
        click_radio_by_text(driver, questions[1], persona["age_group"])

        # --- BLOCK 2: Gender (Radio) ---
        click_radio_by_text(driver, questions[2], persona["gender"])

        # --- BLOCK 3: Consumption Frequency (Radio) ---
        click_radio_by_text(driver, questions[3], persona["frequency"])

        # --- BLOCK 4+: Likert Questions ---
        for q in questions[4:]:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", q)
            time.sleep(0.3)
            
            radios = q.find_elements(By.CSS_SELECTOR, "[role='radio']")
            if len(radios) == 5:
                choice = random.choices([0, 1, 2, 3, 4], weights=persona["likert_weights"], k=1)[0]
                target_radio = radios[choice]
                
                driver.execute_script("arguments[0].click();", target_radio)
                time.sleep(random.uniform(0.7, 1.5))

        # --- BLOCK 5: Submit Form ---
        try:
            submit_btn = driver.find_element(By.XPATH, "//span[text()='Submit']/ancestor::div[@role='button']")
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
            time.sleep(0.5)
            driver.execute_script("arguments[0].click();", submit_btn)
            time.sleep(2) # Give it time to register the submission page
        except Exception as e:
            print(f"Error clicking submit button: {e}")

        print(f"Filled: {persona['name']} | {persona['age_group']} | {persona['gender']} | Freq: {persona['frequency']} | Trait: {persona['trait']}")
        
    except Exception as e:
        print(f"Error during form fill: {e}")
    finally:
        driver.quit()  # Ensure the browser closes to prevent ghost processes
        pass

# --- EXECUTION LOOP ---
count = 0
while count < TOTAL_RESPONSES_NEEDED:
    batch = random.randint(2, 3)
    print(f"\n--- Starting Batch of {batch} ---")
    for _ in range(batch):
        if count >= TOTAL_RESPONSES_NEEDED: break
        fill_form()
        count += 1
        time.sleep(2)
    
    if count < TOTAL_RESPONSES_NEEDED:
        wait = random.randint(240, 300) # ~5 mins
        print(f"Sleeping {wait}s to mimic human behavior...")
        time.sleep(wait)