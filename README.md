🐷 Piggy Financial Advisor
An intelligent personal finance tracker that helps you understand your spending, set savings goals, and make smarter financial decisions.
✨ Features

📄 Smart PDF Upload: Automatically extract transactions from Canadian bank statements (CIBC, TD, RBC, BMO, Scotiabank)
🤖 AI-Powered Categorization: Transactions are automatically categorized using Google's Gemini AI
📊 Visual Analytics: Interactive charts and graphs to visualize spending patterns
🎯 Savings Goals: Set and track progress toward your financial goals
💡 Smart Recommendations: Get personalized financial advice based on your spending habits
🔒 Secure Authentication: User accounts with encrypted password storage

🚀 Getting Started
Prerequisites

Python 3.8 or higher
A Google Gemini API key (for AI features)

Installation

Clone the repository

bashgit clone <your-repo-url>
cd piggy-financial-advisor

Create a virtual environment

bashpython -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

Install dependencies

bashpip install -r requirements.txt

Set up environment variables
Create a .env file in the root directory:

bashGEMINI_API_KEY=your_api_key_here
Or export it in your shell:
bashexport GEMINI_API_KEY=your_api_key_here

Run the application

bashstreamlit run app.py
The app will open in your browser at http://localhost:8501
📁 Project Structure
piggy-financial-advisor/
├── app.py                 # Main application entry point
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── assets/
│   └── piggy_logo.png    # App logo
├── auth/
│   ├── __init__.py       # Auth module init
│   ├── login.py          # Login page
│   ├── signup.py         # Signup page
│   └── auth_utils.py     # Authentication utilities
├── components/
│   ├── charts.py         # Chart components (Altair)
│   └── ui.py             # UI components
├── pages/
│   ├── home.py           # Dashboard page
│   ├── upload.py         # PDF upload page
│   ├── history.py        # Transaction history
│   ├── goals.py          # Savings goals
│   └── settings.py       # User settings
├── services/
│   ├── ai_service.py     # Gemini AI integration
│   ├── pdf_service.py    # PDF extraction logic
│   ├── goal_service.py   # Goals management
│   └── bank_service.py   # Bank connection (future)
└── user_storage.py       # User data persistence
🎯 Usage
1. Create an Account

Select "Sign Up" from the sidebar
Enter your email and password
Click "Sign Up"

2. Upload a Bank Statement

Navigate to the "Upload" page
Upload a PDF bank statement
Click "Process PDF" to extract transactions
Review the extracted data and charts
Click "Save Transactions" to add to your history

3. View Your Dashboard

The "Home" page shows your financial overview
View spending by category
See trends over time
Get AI-powered recommendations

4. Set Savings Goals

Go to the "Goals" page
Create new savings goals
Track your progress with visual indicators

5. Manage Your Account

Visit "Settings" to update your profile
Connect your bank (coming soon)
Export your data as CSV
Manage notifications

🔧 Configuration
Supported Banks

CIBC
TD Bank
RBC (Royal Bank)
BMO (Bank of Montreal)
Scotiabank
Most modern Canadian e-statements

AI Categories
Transactions are automatically categorized into:

Groceries
Dining
Shopping
Transportation
Rent
Bills & Utilities
Entertainment
Subscriptions
Cash Withdrawal
Income
Transfer
Fees & Charges
Miscellaneous

🛡️ Security

Passwords are hashed using SHA-256
User data stored locally in JSON files
API keys should be kept in environment variables
Consider upgrading to bcrypt for production use

🚧 Future Enhancements

 Direct bank API integration
 Budget planning tools
 Bill payment reminders
 Multi-currency support
 Mobile app version
 Export to accounting software
 Spending limit alerts
 Investment tracking

🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request.
📝 License
This project is licensed under the MIT License.
📧 Support
For questions or issues, please open an issue on GitHub or contact support@piggyapp.com
🙏 Acknowledgments

Built with Streamlit
AI powered by Google Gemini
Charts by Altair
PDF parsing with pdfplumber