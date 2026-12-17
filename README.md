1ra terminal

python -m venv env
env\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations eventos
python manage.py migrate         
python manage.py runserver

2da terminal

cd Frontend_Eventos
npm install
copy .env.local.example .env.local
npm run dev