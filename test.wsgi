import sys

# Path to your Flask application directory
sys.path.insert(0, 'D:/pythonproject/Sales')

# Path to virtual environment site-packages
venv_site_packages = r'D:\pythonproject\Sales\venv\Lib\site-packages'
sys.path.insert(0, venv_site_packages)

# Import your Flask application
from test import app

# Define the WSGI application object
application = app
