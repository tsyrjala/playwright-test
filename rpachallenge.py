from playwright.sync_api import Playwright, sync_playwright, expect
import pandas as pd  # Import pandas
from datetime import datetime
import os

def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://rpachallenge.com/")
    with page.expect_download() as download_info:
        with page.expect_popup() as page1_info:
            page.get_by_role("link", name="Download Excel cloud_download").click()
        page1 = page1_info.value
    download = download_info.value
    page1.close()
    
    # Save the file to a specific location
    download_path = r"C:\Users\timos\source\repos\playwright-test\challenge.xlsx"
    download.save_as(download_path)
    print(f"File saved to: {download_path}")

    # Load the data from the Excel file
    df = pd.read_excel(download_path)  # Load the Excel file into a DataFrame

    # Aloita haaste
    page.get_by_role("button", name="Start").click()
    page.wait_for_timeout(500)  # pieni viive


    for _, row in df.iterrows():
        for field, value in row.items():
            field = field.strip()
            # Query fresh each time
            selector = f"[ng-reflect-dictionary-value='{field}'] input, [ng-reflect-dictionary-value='{field}']"
            input_elem = page.locator(selector).first

            # Make sure the element is visible
            input_elem.scroll_into_view_if_needed()
            input_elem.click()

            # Fill or type the value
            try:
                input_elem.fill(str(value))
            except:
                input_elem.type(str(value))

        submit_btn = page.get_by_role("button", name="Submit").first
        submit_btn.click()

    print("✅ Challenge completed!")

    # Generate timestamp
    timestamp = datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
    screenshot_path = os.path.join(os.getcwd(), f"rpa_challenge_{timestamp}.png")



    # Wait and take screenshot
    page.wait_for_timeout(2000)
    screenshot_path = os.path.join(os.getcwd(), "rpa_challenge_result.png")
    result_area = page.locator("div.congratulations")
    result_area.screenshot(path=os.path.join(os.getcwd(), f"rpa_result_{timestamp}.png"))
    #page.screenshot(path=screenshot_path, full_page=True)
    print(f"📸 Screenshot saved to: {screenshot_path}")

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)