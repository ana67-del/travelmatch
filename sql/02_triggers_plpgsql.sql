CREATE OR REPLACE FUNCTION fn_check_offer_budget() RETURNS TRIGGER AS $$
DECLARE
    v_budget NUMERIC(10, 2);
BEGIN
    SELECT max_budget INTO v_budget FROM TripRequests WHERE req_id = NEW.req_id;
    NEW.over_budget := (v_budget IS NOT NULL AND NEW.total_cost > v_budget);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_offer_budget
BEFORE INSERT OR UPDATE OF total_cost ON TripOffers
FOR EACH ROW EXECUTE FUNCTION fn_check_offer_budget();

CREATE OR REPLACE FUNCTION fn_select_offer() RETURNS TRIGGER AS $$
DECLARE
    v_old_status VARCHAR(25);
BEGIN
    IF NEW.is_selected = TRUE AND (OLD.is_selected IS DISTINCT FROM TRUE) THEN
        UPDATE TripOffers SET is_selected = FALSE
        WHERE req_id = NEW.req_id AND offer_id <> NEW.offer_id;

        SELECT status INTO v_old_status FROM TripRequests WHERE req_id = NEW.req_id;

        UPDATE TripRequests
        SET selected_offer_id = NEW.offer_id, status = 'Вариант выбран'
        WHERE req_id = NEW.req_id;

        INSERT INTO RequestHistory(req_id, old_status, new_status, comment)
        VALUES (
            NEW.req_id,
            v_old_status,
            'Вариант выбран',
            'Утвержден вариант №' || NEW.offer_id || ' (' || NEW.provider_name || ', сумма: ' || NEW.total_cost || ' руб.)'
        );
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_select_offer
AFTER UPDATE OF is_selected ON TripOffers
FOR EACH ROW EXECUTE FUNCTION fn_select_offer();

CREATE OR REPLACE FUNCTION fn_log_request_status() RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO RequestHistory(req_id, old_status, new_status, comment)
        VALUES (NEW.req_id, NULL, NEW.status, 'Создана новая заявка на поездку');
    ELSIF TG_OP = 'UPDATE' AND NEW.status IS DISTINCT FROM OLD.status AND NEW.status <> 'Вариант выбран' THEN
        INSERT INTO RequestHistory(req_id, old_status, new_status, comment)
        VALUES (NEW.req_id, OLD.status, NEW.status, 'Статус заявки изменен турменеджером');
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_log_request
AFTER INSERT OR UPDATE OF status ON TripRequests
FOR EACH ROW EXECUTE FUNCTION fn_log_request_status();
