import psycopg2
from config import DB_CONFIG
import logging

logger = logging.getLogger('user_sync')

def get_db_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        return None

def get_all_users():
    """Get all users from database"""
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT ghl_user_id, email, name, deleted FROM public.users;")
                users = cur.fetchall()
                # Return as dict: ghl_user_id -> {email, name, deleted}
                return {user[0]: {"email": user[1], "name": user[2], "deleted": user[3]} for user in users}
        except Exception as e:
            logger.error(f"Error fetching users: {e}")
            return {}
        finally:
            conn.close()
    return {}

def update_user(ghl_user_id, email, name, first_name, last_name, phone, deleted, location_id):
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
                    # Insert new user
                    cur.execute(
                        """INSERT INTO public.users 
                        (ghl_user_id, email, name, first_name, last_name, phone, deleted, last_seen_in_locations) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, ARRAY[%s]);""",
                        (ghl_user_id, email, name, first_name, last_name, phone, deleted, location_id)
                    )
                
                conn.commit()
                logger.debug(f"Updated user {email} in database")
                return True
        except Exception as e:
            logger.error(f"Error updating user {email}: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    return False

def mark_user_deleted(ghl_user_id):
    """Mark a user as deleted in the database"""
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE public.users SET deleted = TRUE, updated_at = CURRENT_TIMESTAMP WHERE ghl_user_id = %s;",
                    (ghl_user_id,)
                )
                conn.commit()
                logger.info(f"Marked user {ghl_user_id} as deleted in database")
                return True
        except Exception as e:
            logger.error(f"Error marking user {ghl_user_id} as deleted: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    return False