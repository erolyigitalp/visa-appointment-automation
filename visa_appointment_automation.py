import re
import time
import smtplib
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException, ElementClickInterceptedException, ElementNotInteractableException

chrome_driver_path = '/path/to/chromedriver'
url = "https://ais.usvisa-info.com/tr-tr/niv/users/sign_in"

# E-mail send function
def send_email(subject, body, to_email):
    from_email = "****************@gmail.com"  # Sender e-mail
    from_password = "****************"

    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))

    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(from_email, from_password)
    text = msg.as_string()
    server.sendmail(from_email, to_email, text)
    server.quit()

def translate_month(month):
    months = {
        "Ocak": "January",
        "Şubat": "February",
        "Mart": "March",
        "Nisan": "April",
        "Mayıs": "May",
        "Haziran": "June",
        "Temmuz": "July",
        "Ağustos": "August",
        "Eylül": "September",
        "Ekim": "October",
        "Kasım": "November",
        "Aralık": "December"
    }
    return months.get(month, month)

def login():
    options = webdriver.ChromeOptions()
    options.add_experimental_option("detach", True)
    options.add_experimental_option("useAutomationExtension", False)
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    options.add_argument("--incognito")


    driver = webdriver.Chrome(options=options)
    driver.set_window_size(1700, 1080)
    driver.set_window_position(0, 0)

    try:

        driver.get(url)

        try:

            username_xpath = "/html/body/div[@class='off-canvas-content']/main/div[@class='mainContent']/div/div[@class='medium-6 column']/div/form/div[@class='input email required user_email']/input"
            password_xpath = "/html/body/div[@class='off-canvas-content']/main/div[@class='mainContent']/div/div[@class='medium-6 column']/div/form/div[@class='input password optional user_password']/input"

            username_input = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, username_xpath)))
            password_input = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, password_xpath)))

            username_input.send_keys("*****************@gmail.com") # Account informations
            password_input.send_keys("**************")

            checkbox_xpath = "//input[@id='policy_confirmed']"
            checkbox = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, checkbox_xpath)))
            driver.execute_script("arguments[0].click();", checkbox)

            submit_button_xpath = "/html/body/div[@class='off-canvas-content']/main/div[@class='mainContent']/div/div[@class='medium-6 column']/div/form/p[1]/input"
            submit_button = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, submit_button_xpath)))
            submit_button.click()

            randevu_tarihi_xpath = "/html/body/div[@class='off-canvas-content']/main/div[2]/div[@class='mainContent']/div[1]/div/div/div[@class='card']/p[@class='consular-appt']"
            randevu_tarihi_element = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, randevu_tarihi_xpath)))

            randevu_tarihi_text = randevu_tarihi_element.text

            tarih_pattern = r'\d{1,2} \w+, \d{4}'
            randevu_tarihi = re.search(tarih_pattern, randevu_tarihi_text).group()
            print("Current Visa Appointment Date:", randevu_tarihi)

            day, month, year = randevu_tarihi.split()
            month = translate_month(month[:-1])
            randevu_tarihi_dt = datetime.strptime(f"{day} {month} {year}", '%d %B %Y')

            devam_et_xpath = "/html/body/div[@class='off-canvas-content']/main/div[2]/div[@class='mainContent']/div[1]/div/div/div[1]/div[@class='medium-6 columns text-right']/ul/li/a"
            devam_et_button = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, devam_et_xpath)))
            devam_et_button.click()

            current_url = driver.current_url
            new_url = current_url.rsplit('/', 1)[0] + "/appointment"

            driver.get(new_url)

            randevu_availability_xpath = "/html/body/div[@class='off-canvas-content']/main/div[@class='mainContent']/div/div/form/fieldset/ol/fieldset/div/div[@id='consulate_left']/div[@id='consulate_date_time_not_available']"
            randevu_availability_element = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, randevu_availability_xpath)))

            randevu_availability_style = WebDriverWait(driver, 10).until(
                lambda d: randevu_availability_element.get_attribute("style")
            )

            if "display: none" in randevu_availability_style:
                print("Appointments are open.")

                takvim_element_xpath = "/html/body/div[@class='off-canvas-content']/main/div[@class='mainContent']/div[@class='row']/div/form/fieldset/ol/fieldset/div/div[@id='consulate_left']/div[@id='consulate_date_time']/li[@id='appointments_consulate_appointment_date_input']/input"
                takvim_element = driver.find_element(By.XPATH, takvim_element_xpath)
                takvim_element.click()
                

                takvim_popup_xpath = "/html/body/div[@id='ui-datepicker-div']"
                takvim_popup_element = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, takvim_popup_xpath)))
                
            # Check calendar
            def check_available_days(calendar_xpath):
                days = driver.find_elements(By.XPATH, f"{calendar_xpath}//td[@data-handler='selectDay']")
                available_days = [day.text for day in days]
                return available_days, driver.find_elements(By.XPATH, f"{calendar_xpath}//td[@data-handler='selectDay']")

            def get_month_year(group):
                month = driver.find_element(By.XPATH, f"/html/body/div[@id='ui-datepicker-div']/div[@class='ui-datepicker-group ui-datepicker-group-{group}']/div/div/span[@class='ui-datepicker-month']").text
                year = driver.find_element(By.XPATH, f"/html/body/div[@id='ui-datepicker-div']/div[@class='ui-datepicker-group ui-datepicker-group-{group}']/div/div/span[@class='ui-datepicker-year']").text
                return datetime.strptime(f"1 {month} {year}", '%d %B %Y')

            first_available_date = None

            while True:
                # Check current month
                current_month_calendar_xpath = "/html/body/div[@id='ui-datepicker-div']/div[@class='ui-datepicker-group ui-datepicker-group-first']/table"
                next_month_calendar_xpath = "/html/body/div[@id='ui-datepicker-div']/div[@class='ui-datepicker-group ui-datepicker-group-last']/table"

                available_days_current_month, current_month_elements = check_available_days(current_month_calendar_xpath)
                if available_days_current_month:
                    first_available_day = available_days_current_month[0]
                    first_available_day_element = current_month_elements[0]
                    first_available_day_element.click()
                    current_month = driver.find_element(By.XPATH, '/html/body/div[@id=\'ui-datepicker-div\']/div[@class=\'ui-datepicker-group ui-datepicker-group-first\']/div/div/span[@class=\'ui-datepicker-month\']').text
                    current_year = driver.find_element(By.XPATH, '/html/body/div[@id=\'ui-datepicker-div\']/div[@class=\'ui-datepicker-group ui-datepicker-group-first\']/div/div/span[@class=\'ui-datepicker-year\']').text
                    first_available_date = datetime.strptime(f"{first_available_day} {current_month} {current_year}", '%d %B %Y')
                    print(f"Closest available appointment date: {first_available_day} {current_month} {current_year}")
                else:
                    available_days_next_month, next_month_elements = check_available_days(next_month_calendar_xpath)
                    if available_days_next_month:
                        first_available_day = available_days_next_month[0]
                        first_available_day_element = next_month_elements[0]
                        first_available_day_element.click()
                        next_month = driver.find_element(By.XPATH, '/html/body/div[@id=\'ui-datepicker-div\']/div[@class=\'ui-datepicker-group ui-datepicker-group-last\']/div/div/span[@class=\'ui-datepicker-month\']').text
                        next_year = driver.find_element(By.XPATH, '/html/body/div[@id=\'ui-datepicker-div\']/div[@class=\'ui-datepicker-group ui-datepicker-group-last\']/div/div/span[@class=\'ui-datepicker-year\']').text
                        first_available_date = datetime.strptime(f"{first_available_day} {next_month} {next_year}", '%d %B %Y')
                        print(f"Closest available appointment date: {first_available_day} {next_month} {next_year}")
                    else:
                        current_checked_year = int(driver.find_element(By.XPATH, '/html/body/div[@id="ui-datepicker-div"]/div[@class="ui-datepicker-group ui-datepicker-group-last"]/div/div/span[@class="ui-datepicker-year"]').text)

                        if current_checked_year > randevu_tarihi_dt.year:
                            print("The calendar has passed the current appointment year. There are no earlier dates available.")
                            break
                        else:
                            next_month_button_xpath = "/html/body/div[@id='ui-datepicker-div']/div[@class='ui-datepicker-group ui-datepicker-group-last']/div/a"
                            next_month_button = driver.find_element(By.XPATH, next_month_button_xpath)
                            next_month_button.click()
                            continue

                if first_available_date and first_available_date < randevu_tarihi_dt:
                    print("A closer appointment date than the current appointment date has been found.")
                    
                    try:

                        time_select_xpath = "/html/body/div[@class='off-canvas-content']/main/div[@class='mainContent']/div/div/form/fieldset/ol/fieldset/div/div[@id='consulate_left']/div[@id='consulate_date_time']/li[@id='appointments_consulate_appointment_time_input']/select"
                        time_select_element = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, time_select_xpath)))
                        time_select_element.click()

                        WebDriverWait(driver, 5).until(
                            lambda d: len(time_select_element.find_elements(By.TAG_NAME, 'option')) > 1
                        )

                        # İkinci saat seçeneğini seç
                        available_time_options = time_select_element.find_elements(By.TAG_NAME, 'option')
                        print(f"Available time options: {[option.text for option in available_time_options]}")

                        if len(available_time_options) > 1:

                            if len(available_time_options) > 4: continue
                            
                            available_time_options[1].click() # First option always default blank option, we are choosing the second option.

                            change_button_xpath = "/html/body/div[@class='off-canvas-content']/main/div[@class='mainContent']/div/div/form/div[@class='text-right']/fieldset/ol/li/input"
                            change_button_element = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, change_button_xpath)))
                            change_button_element.click()

                            confirm_button_xpath = "/html/body/div[@class='reveal-overlay']/div/div/a[@class='button alert']"
                            confirm_button_element = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, confirm_button_xpath)))
                            confirm_button_element.click()

                            # Başarılı işlem sonrası email gönder
                    #        send_email(
                    #            subject="Randevu Tarihi Başarıyla Değiştirildi",
                    #            body=f"Randevunuz başarıyla {first_available_date.strftime('%d %B %Y')} tarihine değiştirildi.",
                    #            to_email="erolyigitalp@gmail.com"
                    #        )
                            break  # İşlem başarılıysa döngüden çık
                        else:
                            print(f"{first_available_date.strftime('%d %B %Y')} The times for that date could not be loaded; another date is being sought...")
                            continue

                    except (TimeoutException, ElementNotInteractableException, ElementClickInterceptedException) as e:
                        print(f"{first_available_date.strftime('%d %B %Y')} The times for that date could not be loaded ({e}), another date is being sought...")
                        continue

                else:
                    print("No appointment date closer than your current appointment date was found.")
                    break
            else:
                print("There is no appointment in Istanbul.")

        except TimeoutException:
            print("The appointment date could not be found. It will try again in 3 minutes...")

    except WebDriverException as e:
        print(f"WebDriver hatası: {e}. 3 dakika sonra tekrar denenecek...")
    
    finally:
        driver.quit()

while True:
    login()
    print("Wait 3 minutes...")
