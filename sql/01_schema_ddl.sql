CREATE TABLE Employees (
    emp_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    department VARCHAR(60) NOT NULL,
    position VARCHAR(60) NOT NULL,
    email VARCHAR(80) UNIQUE NOT NULL
);

CREATE TABLE Managers (
    mgr_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(80) UNIQUE NOT NULL
);

CREATE TABLE Cities (
    city_id SERIAL PRIMARY KEY,
    city_name VARCHAR(60) NOT NULL,
    country VARCHAR(60) NOT NULL DEFAULT 'Россия',
    region_type VARCHAR(30) NOT NULL
);

CREATE TABLE TripRequests (
    req_id SERIAL PRIMARY KEY,
    mgr_id INT NOT NULL REFERENCES Managers(mgr_id) ON UPDATE CASCADE,
    origin_city_id INT NOT NULL REFERENCES Cities(city_id),
    dest_city_id INT NOT NULL REFERENCES Cities(city_id),
    created_at DATE NOT NULL DEFAULT CURRENT_DATE,
    depart_date DATE NOT NULL,
    return_date DATE NOT NULL,
    travelers_count INT NOT NULL CHECK (travelers_count > 0),
    max_budget NUMERIC(10, 2) NULL CHECK (max_budget > 0),
    status VARCHAR(25) NOT NULL DEFAULT 'Новая',
    selected_offer_id INT NULL,
    CONSTRAINT chk_cities_diff CHECK (origin_city_id <> dest_city_id),
    CONSTRAINT chk_depart_not_past CHECK (depart_date >= created_at),
    CONSTRAINT chk_return_after_depart CHECK (return_date > depart_date)
);

CREATE TABLE RequestEmployees (
    req_id INT NOT NULL REFERENCES TripRequests(req_id) ON DELETE CASCADE,
    emp_id INT NOT NULL REFERENCES Employees(emp_id) ON DELETE RESTRICT,
    role_in_trip VARCHAR(40) NOT NULL DEFAULT 'Участник',
    PRIMARY KEY (req_id, emp_id)
);

CREATE TABLE TripOffers (
    offer_id SERIAL PRIMARY KEY,
    req_id INT NOT NULL REFERENCES TripRequests(req_id) ON DELETE CASCADE,
    provider_name VARCHAR(80) NOT NULL,
    transfer_type VARCHAR(40) NOT NULL,
    hotel_name VARCHAR(80) NOT NULL,
    meal_plan VARCHAR(30) NOT NULL,
    excursion_info VARCHAR(120) NULL,
    total_cost NUMERIC(10, 2) NOT NULL CHECK (total_cost > 0),
    over_budget BOOLEAN NOT NULL DEFAULT FALSE,
    is_selected BOOLEAN NOT NULL DEFAULT FALSE
);

ALTER TABLE TripRequests
    ADD CONSTRAINT fk_selected_offer
    FOREIGN KEY (selected_offer_id) REFERENCES TripOffers(offer_id) ON DELETE SET NULL;

CREATE TABLE RequestHistory (
    hist_id SERIAL PRIMARY KEY,
    req_id INT NOT NULL REFERENCES TripRequests(req_id) ON DELETE CASCADE,
    changed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    old_status VARCHAR(25) NULL,
    new_status VARCHAR(25) NOT NULL,
    comment VARCHAR(150) NOT NULL
);

CREATE INDEX idx_requests_dates ON TripRequests(depart_date, return_date);
CREATE INDEX idx_requests_dest ON TripRequests(dest_city_id);
CREATE INDEX idx_offers_req_cost ON TripOffers(req_id, total_cost);
