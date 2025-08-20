#SCRAPPERFORURCS
import time
import os
import zipfile
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
import pandas as pd
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException  # Added import

path = r'C:\Users\sijus\Desktop'  # Windows path
templist = []
url = "https://rgcs-proxy.prod.yesb.juspay.net/UPI/login"
loginID = os.environ.get("SCRAPPER_LOGIN_ID")
password = os.environ.get("SCRAPPER_PASSWORD")

chrome_options = Options()
chrome_options.add_experimental_option("prefs", {"plugins.always_open_pdf_externally": True})

driver = webdriver.Chrome(options=chrome_options)

try:
    driver.get(url)
    driver.implicitly_wait(10)

    try:
        driver.find_element(By.XPATH, "//input[@id='loginIDText']").send_keys(loginID)
        driver.find_element(By.XPATH, "//input[@name='passwordText']").send_keys(password)
        driver.implicitly_wait(3)
        driver.find_element(By.XPATH, "//button[@id='loginBtn']").click()
        driver.implicitly_wait(10)
        driver.find_element(By.XPATH, "//*[@id='Transaction Search']/a").click()
        driver.implicitly_wait(5)
        driver.find_element(By.XPATH, "//*[@id='Transaction Search']/ul/li/a").click()
    except NoSuchElementException:
        print("Element not found on the page")

    csv_filename = r" "  # GIVE THE CSV FILE NAME HERE
    data = pd.read_csv(csv_filename)

    for index, row in data.iterrows():
        transaction_id = row["Processor_Reference_Id"]
        transaction_date = row["Transaction_date"]
        driver.implicitly_wait(10)
        driver.find_element(By.XPATH, "//*[@id='transactionDate']").send_keys(transaction_date)
        driver.find_element(By.XPATH, "//*[@id='txnId']").send_keys(transaction_id)
        driver.implicitly_wait(2)
        driver.find_element(By.XPATH, "/html/body/div[1]/header/div/div[2]/span").click()
        driver.implicitly_wait(10)
        driver.find_element(By.XPATH, "//*[@id='searchButon']").click()
        driver.implicitly_wait(10)
        driver.find_element(By.XPATH,"//*[@id='example']/tbody/tr/td[12]/a").click()
        driver.implicitly_wait(10)

        txn_id = driver.find_element(By.XPATH,'//*[@id="searchForm"]/div[1]/div[2]/div/div/table/tbody/tr[1]/td[2]').text
        txn_amt = driver.find_element(By.XPATH,'//*[@id="searchForm"]/div[1]/div[2]/div/div/table/tbody/tr[1]/td[4]').text
        txn_rrn = driver.find_element(By.XPATH,'//*[@id="searchForm"]/div[1]/div[2]/div/div/table/tbody/tr[2]/td[2]').text
        txn_date_time = driver.find_element(By.XPATH,'//*[@id="searchForm"]/div[1]/div[2]/div/div/table/tbody/tr[2]/td[4]').text
        txn_status = driver.find_element(By.XPATH,'//*[@id="searchForm"]/div[1]/div[2]/div/div/table/tbody/tr[4]/td[4]').text

        parent_panel = driver.find_element(By.XPATH,'//*[@id="accordion"]')
        child_panel = parent_panel.find_elements(By.XPATH,"./div")  # Fixed XPath for child panels
        print(len(child_panel))

        for child in child_panel:
            heading = child.find_element(By.XPATH, './div[1]/h4/a').text
            print(heading, "heading")
            reason = child.find_element(By.XPATH, './/table/tbody/tr[2]/td[4]').get_attribute("textContent")
            price = child.find_element(By.XPATH, './/table/tbody/tr[1]/td[4]').get_attribute("textContent")
            approve_dt = child.find_element(By.XPATH, './/table/tbody/tr[5]/td[4]').get_attribute("textContent")

            Table_dict = {
                'UpiRequestId': txn_id,
                'Amount': txn_amt,
                'RRN': txn_rrn,
                'Date&Time': txn_date_time,
                'Status': txn_status,
                heading: [approve_dt, reason, price]
            }
            templist.append(Table_dict)

        driver.implicitly_wait(10)
        driver.find_element(By.XPATH, "//*[@id='backButton']").click()

    # Save DataFrame after loop
    df = pd.DataFrame(templist)
    df.to_csv(os.path.join(path, 'Loadtest125.csv'), index=False)

except Exception as e:
    try:
        driver.find_element(By.XPATH, "/html/body/div[1]/header/div/div[2]/ul/li/a").click()
        driver.implicitly_wait(10)
        driver.find_element(By.XPATH, "/html/body/div[1]/header/div/div[2]/ul/li/ul/li[3]/a").click()
        driver.implicitly_wait(10)
    except Exception:
        pass
    print(f"An error occurred while loading page : {e}")

finally:
    try:
        driver.find_element(By.XPATH, "/html/body/div[1]/header/div/div[2]/ul/li/a").click()
        driver.implicitly_wait(2)
        driver.find_element(By.XPATH, "/html/body/div[1]/header/div/div[2]/ul/li/ul/li[3]/a").click()
        driver.implicitly_wait(5)
    except Exception:
        pass
    driver.quit()
    print("quit the driver")