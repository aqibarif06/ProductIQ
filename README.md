# ProductIQ — E-Commerce Product Recommendation System

ProductIQ is a Flask-based e-commerce product recommendation web application that helps users discover products through trending product listings and content-based recommendations.

**Live Demo:** https://productiq-p9mp.onrender.com  
**GitHub Repository:** https://github.com/aqibarif06/ProductIQ

## Features

- **Trending Products:** Displays popular products based on product ratings and review information.
- **Content-Based Recommendations:** Recommends similar products using TF-IDF vectorization and cosine similarity.
- **User Authentication:** User registration and login functionality.
- **Password Security:** Password hashing using Flask-Bcrypt.
- **Product Information:** Displays product names, brands, ratings, review counts, and images.
- **Cloud Database:** Stores user account information using TiDB Cloud (MySQL-compatible database).
- **Deployment:** Hosted on Render.

## Tech Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Machine Learning | Scikit-learn, TF-IDF, Cosine Similarity |
| Data Processing | Pandas, NumPy |
| Database | TiDB Cloud, MySQL, Flask-SQLAlchemy |
| Authentication | Flask-Bcrypt |
| Frontend | HTML, CSS, Jinja2 |
| Deployment | Render, Gunicorn |
| Version Control | Git, GitHub |

## How Recommendations Work

ProductIQ uses a content-based filtering approach:

1. Product tags are extracted from the dataset.
2. TF-IDF converts product tags into numerical feature vectors.
3. Cosine similarity measures the similarity between products.
4. Products with the highest similarity scores are returned as recommendations.

This approach recommends products based on their content and characteristics rather than user purchase history.

## Project Structure

```text
ProductIQ/
│
├── app.py
├── requirements.txt
├── recommendations code.ipynb
├── marketing_sample_for_walmart_com-walmart_com_product_review__20200701_20201231__5k_data.tsv
│
├── models/
│   ├── clean_data.csv
│   └── trending_products.csv
│
├── templates/
│   ├── index.html
│   └── main.html
│
└── static/
    ├── img/
    └── v.mp4
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/aqibarif06/ProductIQ.git
cd ProductIQ
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=your_database_host
DB_PORT=4000
DB_USER=your_database_username
DB_PASSWORD=your_database_password
DB_NAME=ecommerce
SECRET_KEY=your_secret_key
```

Replace the placeholder values with your own database credentials and secret key.

### 5. Initialize the database

```bash
flask --app app init-db
```

### 6. Run the application

```bash
python app.py
```

Open the application at:

```text
http://127.0.0.1:5000
```

## Deployment

The application is deployed using:

- **Render:** Flask application hosting.
- **TiDB Cloud:** Cloud database.
- **Gunicorn:** Production WSGI server.

## Dataset

The project uses a Walmart product review dataset containing product information, including names, brands, ratings, review counts, descriptions, images, and product tags.

## Future Improvements

- Support partial product-name and category-based searches.
- Improve recommendation ranking.
- Explore hybrid recommendation techniques.
- Improve the user interface and shopping experience.

---

**Developed as a machine learning and web development project.**
