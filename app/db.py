import os
import psycopg2


def get_db_config() -> dict:
    return {
        "dbname": os.getenv("DB_NAME", "travelmatch_db"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", "password"),
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "5432")),
    }


class TravelMatchRepository:
    """Слой доступа к данным PostgreSQL (отделён от UI)."""

    def __init__(self, conn):
        self.conn = conn

    @classmethod
    def connect(cls, config: dict | None = None):
        cfg = config or get_db_config()
        conn = psycopg2.connect(**cfg)
        return cls(conn)

    def fetch_offers(
        self,
        req_id: int,
        max_price: float | None = None,
        transfer_type: str | None = None,
        hide_over_budget: bool = False,
    ) -> list[tuple]:
        transfer_val = None if (not transfer_type or transfer_type == "Все") else transfer_type
        query = """
            SELECT offer_id, provider_name, transfer_type, hotel_name, meal_plan,
                   COALESCE(excursion_info, '—'), total_cost,
                   CASE WHEN over_budget THEN 'ПРЕВЫШЕНИЕ!' ELSE 'В лимите' END,
                   CASE WHEN is_selected THEN 'ДА' ELSE 'Нет' END,
                   over_budget, is_selected
            FROM TripOffers
            WHERE req_id = %s
              AND (%s IS NULL OR total_cost <= %s)
              AND (%s IS NULL OR transfer_type ILIKE %s)
              AND (%s = FALSE OR over_budget = FALSE)
            ORDER BY total_cost ASC;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    query,
                    (
                        req_id,
                        max_price,
                        max_price,
                        transfer_val,
                        f"%{transfer_val}%" if transfer_val else None,
                        hide_over_budget,
                    ),
                )
                return cur.fetchall()
        except Exception:
            self.conn.rollback()
            raise

    def approve_offer(self, offer_id: int) -> None:
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE TripOffers SET is_selected = TRUE WHERE offer_id = %s;",
                    (offer_id,),
                )
                self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def fetch_budget_calc(self, req_id: int) -> list[tuple]:
        query = """
            SELECT r.req_id, o.provider_name, o.total_cost,
                   ROUND(o.total_cost / r.travelers_count, 2),
                   (r.max_budget - o.total_cost)
            FROM TripRequests r
            JOIN TripOffers o ON r.req_id = o.req_id
            WHERE r.req_id = %s
            ORDER BY o.total_cost ASC;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(query, (req_id,))
                return cur.fetchall()
        except Exception:
            self.conn.rollback()
            raise

    def fetch_history(self, limit: int = 100) -> list[tuple]:
        query = """
            SELECT hist_id, req_id, changed_at, COALESCE(old_status, '—'), new_status, comment
            FROM RequestHistory
            ORDER BY changed_at DESC
            LIMIT %s;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(query, (limit,))
                return cur.fetchall()
        except Exception:
            self.conn.rollback()
            raise

    def fetch_departments_report(self) -> list[tuple]:
        query = """
            SELECT e.department, COUNT(DISTINCT r.req_id), COUNT(re.emp_id),
                   COALESCE(SUM(o.total_cost), 0), COALESCE(ROUND(AVG(o.total_cost), 2), 0)
            FROM Employees e
            JOIN RequestEmployees re ON e.emp_id = re.emp_id
            JOIN TripRequests r ON re.req_id = r.req_id
            JOIN TripOffers o ON r.selected_offer_id = o.offer_id
            GROUP BY e.department
            ORDER BY SUM(o.total_cost) DESC;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(query)
                return cur.fetchall()
        except Exception:
            self.conn.rollback()
            raise

    def fetch_destinations_report(self) -> list[tuple]:
        query = """
            SELECT c.city_name, COUNT(r.req_id), MIN(o.total_cost), MAX(o.total_cost), ROUND(AVG(o.total_cost), 2)
            FROM TripRequests r
            JOIN Cities c ON r.dest_city_id = c.city_id
            JOIN TripOffers o ON r.selected_offer_id = o.offer_id
            GROUP BY c.city_name
            ORDER BY COUNT(r.req_id) DESC;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(query)
                return cur.fetchall()
        except Exception:
            self.conn.rollback()
            raise

    def close(self) -> None:
        if self.conn and not self.conn.closed:
            self.conn.close()
