## Demo

![Automation](demo/automation_found_appointment.png)

# Visa Appointment Automation

This project automates checking for earlier appointment availability on the US visa scheduling website using Python and Selenium.

The script logs into the visa scheduling system, reads the current appointment date, scans the available calendar dates, and attempts to reschedule automatically if an earlier date is found.

## Features

- Automated login to the visa scheduling website
- Reads the current appointment date
- Scans the appointment calendar for earlier dates
- Compares available dates with the current appointment
- Attempts to reschedule automatically if an earlier date is available
- Retry loop that periodically checks for new appointments
- Optional email notification functionality
- Basic exception handling for Selenium interaction errors

## Technologies Used

- Python
- Selenium
- SMTP (email notifications)
- Regex
- Datetime

## Project Structure

visa-appointment-automation
│
├── visa_appointment_automation.py
├── README.md
├── requirements.txt
└── demo
├───── screenshot1.png
├───── screenshot2.png
└───── demo-video.mp4

## Project Status

This project was originally developed for a previous version of the visa scheduling website. Since the website structure has changed over time, some selectors may require updates to work with the current version of the site.

## Security Notice

All credentials and personal information were removed from the source code before publishing.

## How It Works

1. The script logs into the visa scheduling website.
2. It retrieves the current appointment date.
3. It navigates to the appointment calendar.
4. It scans available appointment dates.
5. If an earlier date is found, the script attempts to reschedule automatically.

## Demo

Screenshots and demo videos are included in the `demo` folder.

## Notes

This project demonstrates:

- browser automation using Selenium
- DOM interaction and XPath navigation
- date parsing and comparison
- automation scripting
- solving a real-world problem using Python