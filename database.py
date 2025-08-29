import psycopg2
from config import DB_CONFIG
import logging
import psycopg2.pool

logger = logging.getLogger('user_sync')

# Create connection pool
connection_pool = psycopg2.pool.SimpleConnectionPool(
    minconn=1,
    maxconn=20,
    **DB_CONFIG
)

def get_db_connection():
    try:
        return connection_pool.getconn()
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        return None
def return_db_connection(conn):
    if conn:
        connection_pool.putconn(conn)    

def get_all_users():
    """Get all users from database with their locations"""
    conn = get_db_connection()
    users = {}
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT ghl_user_id, email, name, first_name, last_name, phone, deleted, 
                           last_seen_in_locations 
                    FROM public.users;
                """)
                for row in cur.fetchall():
                    users[row[0]] = {
                        'email': row[1],
                        'name': row[2],
                        'first_name': row[3],
                        'last_name': row[4],
                        'phone': row[5],
                        'deleted': row[6],
                        'locations': row[7]  # This is the array of location IDs
                    }
            logger.info(f"Fetched {len(users)} users from database with locations")
        except Exception as e:
            logger.error(f"Error fetching users: {e}")
        finally:
            conn.close()
    return users

def update_user(ghl_user_id, email, name, first_name, last_name, phone, deleted, location_id=None):
    """Update or insert a user record"""
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                # Check if user exists
                cur.execute("SELECT ghl_user_id FROM public.users WHERE ghl_user_id = %s;", (ghl_user_id,))
                exists = cur.fetchone()
                
                if exists:
                    # Update existing user
                    if location_id:
                        cur.execute(
                            """UPDATE public.users 
                            SET email = %s, name = %s, first_name = %s, last_name = %s, 
                                phone = %s, deleted = %s, 
                                last_seen_in_locations = array_append(last_seen_in_locations, %s),
                                updated_at = CURRENT_TIMESTAMP
                            WHERE ghl_user_id = %s;""",
                            (email, name, first_name, last_name, phone, deleted, location_id, ghl_user_id)
                        )
                    else:
                        cur.execute(
                            """UPDATE public.users 
                            SET email = %s, name = %s, first_name = %s, last_name = %s, 
                                phone = %s, deleted = %s, 
                                updated_at = CURRENT_TIMESTAMP
                            WHERE ghl_user_id = %s;""",
                            (email, name, first_name, last_name, phone, deleted, ghl_user_id)
                        )
                    logger.debug(f"Updated user {email} in database")
                else:
                    # Insert new user
                    if location_id:
                        cur.execute(
                            """INSERT INTO public.users 
                            (ghl_user_id, email, name, first_name, last_name, phone, deleted, last_seen_in_locations) 
                            VALUES (%s, %s, %s, %s, %s, %s, %s, ARRAY[%s]);""",
                            (ghl_user_id, email, name, first_name, last_name, phone, deleted, location_id)
                        )
                    else:
                        cur.execute(
                            """INSERT INTO public.users 
                            (ghl_user_id, email, name, first_name, last_name, phone, deleted) 
                            VALUES (%s, %s, %s, %s, %s, %s, %s);""",
                            (ghl_user_id, email, name, first_name, last_name, phone, deleted)
                        )
                    logger.info(f"Added new user {email} to database")
                
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Error updating user {email}: {e}")
            conn.rollback()
            return False
        finally:
            return_db_connection(conn)  # RETURN TO POOL INSTEAD OF CLOSING
    return False

def mark_user_deleted(ghl_user_id):
    """Mark a user as deleted in the database"""
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE public.users SET deleted = TRUE, updated_at = CURRENT_TIMESTAMP WHERE ghl_user_id = %s RETURNING email;",
                    (ghl_user_id,)
                )
                email = cur.fetchone()[0]
                conn.commit()
                logger.warning(f"Marked user {email} as deleted in database")
                return True
        except Exception as e:
            logger.error(f"Error marking user {ghl_user_id} as deleted: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    return False