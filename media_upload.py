from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from time import sleep
import subprocess
from dotenv import load_dotenv
from os import getenv
import requests
from time import sleep
from subprocess import run
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
from parameters import product_limit, media_limit # Don't forget to update the parameters as time goes on!

# Just need the ID, image ID to ID, and list of files to upload. 
load_dotenv()
token = getenv('printify_api_key')

headers = {
    'Authorization': f"Bearer {token}"    
}

def get_requests_with_params(request_url, headers, params=None):
    response = requests.get(request_url, headers=headers, params=params)
    if response.status_code == 200:
        # Parse the JSON response
        data = response.json()
        # print(json.dumps(data, indent=4))
        return data
    else:
        print(f'Request failed with status code {response.status_code}')
        data = response.json()
        # print(json.dumps(data, indent=4))
        return data
    
def get_products_with_params(request_url, headers, params=None):
    global dict_iter
    response = requests.get(request_url, headers=headers, params=params)
    if response.status_code == 200:
        # Parse the JSON response
        product_info = response.json()
        for item in product_info["data"]:
            blueprint_id = item["blueprint_id"]
            if blueprint_id != 1149:
                print("Skipping this item, it's not a puzzle.")
                print(blueprint_id)
            elif blueprint_id == 1149:
                # print(item.get("id"))
                product_id = item.get("id")
                mockups_to_upload[str(dict_iter)] = {}
                mockups_to_upload[str(dict_iter)] = {"id": product_id}
                # print(mockups_to_upload)
                print_areas = item.get("print_areas", [])
                placeholders = print_areas[0].get("placeholders", [])
                variants = item.get("variants", [])
                for item in placeholders:
                    for i in variants:
                        if i['title'] == "1014 pcs (Horizontal)":
                            if i['is_enabled'] is False:
                                mockups_to_upload[str(dict_iter)]["aspect_ratio"] = "vertical"
                            elif i['is_enabled'] is True:
                                mockups_to_upload[str(dict_iter)]["aspect_ratio"] = "horizontal"
                for item in placeholders:
                    images = item.get("images", [])
                    image_id = images[0]["id"]
                    print(images)
                    print("----")
                    # image_id = images.get("id")
                    # print(image_id)
                mockups_to_upload[str(dict_iter)]["image id"] = image_id
                mockups_to_upload[str(dict_iter)]["image filenames"] = [image_id+"_base.png", image_id+"_1014_mockup.png", image_id+"_520_mockup.png", image_id+"_252_mockup.png", image_id+"_110_mockup.png", image_id+"_main.png"]

                dict_iter += 1
# ID for The Puzzle Portal Printify Shop. 
tpp_shop_id = '20378635'

# API endpoint for seeing what products we have created for The Puzzle Portal. 
get_tpp_products = f"https://api.printify.com/v1/shops/{tpp_shop_id}/products.json"
mockups_to_upload = {}

# Let's get that info. 
# product_info = get_requests(get_tpp_products_url, headers)
dict_iter = 0
page = 1
while page != product_limit+1:
    params = {
        "limit": 50,  # Limit for images is 100, limit for products is 50. 
        "page": page
    }
    get_products_with_params(get_tpp_products, headers, params=params)
    page += 1 # <--- 
    print(f"New page: {page}")
    print(params)



print(mockups_to_upload)

command = [
    r'"C:\Program Files\Google\Chrome\Application\chrome.exe"',
    '--remote-debugging-port=9222',
    '--user-data-dir="C:\\selenium-session23' # IMPORTANT! Apparenty this directory needs to get changed otherwise cloudflare gets pissed
]

subprocess.Popen(' '.join(command), shell=True)

# Define Chrome options
options = webdriver.ChromeOptions()
options.debugger_address = "127.0.0.1:9222"  # Match the port from step 1

# Connect to the existing Chrome session
driver = webdriver.Chrome(service=Service(), options=options)


# sleep(90)

with open("C:\\Users\\msise\\OneDrive\\Documents\\websites\\gp2u\\scripts\\upload_statuses.json", "r") as file:
    upload_statuses = json.load(file)

# Now Selenium has taken control of your open Chrome session
for i in mockups_to_upload.items():
    print(i)
    print(type(i))
    print(i[1]['id'])
    cleared =  False
    if i[1]['id'] not in upload_statuses["finished_products"]:
        url_string = "https://printify.com/app/mockup-library/shops/20378635/products/"+i[1]['id']
        sleep(3)
        driver.get(url_string)
        for image in i[1]["image filenames"]:
            if image not in upload_statuses["uploaded_pictures"]:
                if i[1]["aspect_ratio"] == "horizontal":
                    file_path = f"C:\\Users\\msise\\OneDrive\\Documents\\websites\\gp2u\\mockups\\horizontal mockup images\\{image}"
                    print(file_path)
                elif i[1]["aspect_ratio"] == "vertical":
                    file_path = f"C:\\Users\\msise\\OneDrive\\Documents\\websites\\gp2u\\mockups\\vertical mockup images\\{image}"
                    print(file_path)
                sleep(2)


                if cleared is False:
                    wait = WebDriverWait(driver, 10)
                    clear_buttons = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'pfy-icon[name="clear"]')))

                    # Click each button using JavaScript
                    for button in clear_buttons:
                        driver.execute_script("arguments[0].click();", button)
                        sleep(1)
                        print("Clearing existing images. 🪟")
                cleared = True


                # Locate and click the 'Upload from device' button
                # Wait for the element to be present
                upload_button = driver.find_element(By.CSS_SELECTOR, 'button[data-analyticsid="mockupLibraryNavigationUpload"]')

                # Click the button
                upload_button.click()
                print("Clicked upload waiting 2 seconds")
                sleep(2)
                file_input = driver.find_element(By.CSS_SELECTOR, "input[type='file']")

                # Send the file path to the file input
                file_input.send_keys(file_path)
                print(f"Attemping to upload {file_path}")
                sleep(5)
                upload_statuses["uploaded_pictures"].append(image)
                if "base" in image: # these two next ones are larger and take extra time, there is a better way
                    print("Waiting 15 seconds for base.")
                    sleep(15)
                elif "main" in image:
                    print("Waiting 7 seconds for main.")
                    sleep(7)
                with open("upload_statuses.json", "w") as file:
                    json.dump(upload_statuses, file, indent=4)

        items = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'ul.mockups-list-grid .mockup-container')))
        sleep(1)

        sleep(5)

        for clicks in range(min(6, 6)):
            sleep(0.5)
            items = driver.find_elements(By.CSS_SELECTOR, 'ul.mockups-list-grid .mockup-container')
            item = items[clicks]

            # Find the checkbox inside the container
            checkbox = item.find_element(By.CSS_SELECTOR, '.checkbox-checkbox')
            
            # Wait until the checkbox is clickable
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable(checkbox))

            # Scroll to it or move to it if needed
            ActionChains(driver).move_to_element(checkbox).perform()
            
            # Click the checkbox specifically
            checkbox.click()
            sleep(1)
    

# Click the button
        print('waiting 5 ')
        sleep(5)
        # Find the "Context 2" button using its text
# Find the "Uploaded by me" button using its data-testid attribute
        uploaded_by_me_button =  driver.find_element(By.XPATH, "//button[contains(., 'Printify mockups')]")

        # Click the button
        uploaded_by_me_button.click()
        print("Waiting 3")
        sleep(6)
        # Find the "Context 2" button using its text
        context_2_button = driver.find_element(By.XPATH, "//button[contains(., 'Context 2')]")

        # Click the button
        context_2_button.click()
        sleep(2)
        mockup_items = driver.find_elements(By.CSS_SELECTOR, "ul.mockups-list-grid li.item")

# Ensure there are enough items
        print("Trying to click mockup items")
        if len(mockup_items) >= 4:
            # Click the checkbox inside the first item
            checkbox_1 = mockup_items[0].find_element(By.CSS_SELECTOR, ".checkbox-checkbox")
            checkbox_1.click()
            sleep(2)

            # Click the checkbox inside the fourth item
            checkbox_4 = mockup_items[3].find_element(By.CSS_SELECTOR, ".checkbox-checkbox")
            checkbox_4.click()

        context_1_button = driver.find_element(By.XPATH, "//button[contains(., 'Context 1')]")
        context_1_button.click()
        sleep(2)
        mockup_items = driver.find_elements(By.CSS_SELECTOR, "ul.mockups-list-grid li.item")

# Ensure there are enough items
        if len(mockup_items) >= 4:
            # Find and click the checkbox inside the 4th item (index 3)
            checkbox = mockup_items[3].find_element(By.CSS_SELECTOR, ".checkbox-checkbox")
            checkbox.click()
            sleep(2)

        back_button = driver.find_element(By.XPATH, "//button[contains(., 'Back')]")
        back_button.click()
        mockup_items = driver.find_elements(By.CSS_SELECTOR, "ul.mockups-list-grid li.item")

# Ensure there are enough items
        print("Trying to click mockup items")
        if len(mockup_items) >= 4:
            # Click the checkbox inside the 4th item
            checkbox = mockup_items[3].find_element(By.CSS_SELECTOR, ".checkbox-checkbox")
            checkbox.click()
            sleep(5)  # Still using 5 seconds for now, can fine-tune later
            button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Save selection')]"))
            )
            button.click()
        upload_statuses["finished_products"].append(i[1]['id'])
        with open("upload_statuses.json", "w") as file:
            json.dump(upload_statuses, file, indent=4)
        print("Waiting for 10.")
        sleep(10)
