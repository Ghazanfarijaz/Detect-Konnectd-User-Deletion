# cleanup_duplicates.py
from database import get_db_connection
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('cleanup')

def cleanup_duplicates():
    """Remove duplicate users from the database"""
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                # Find duplicate users (same email and location_id)
                cur.execute("""
                    SELECT email, location_id, COUNT(*) 
                    FROM public.users 
                    GROUP BY email, location_id 
                    HAVING COUNT(*) > 1;
                """)
                duplicates = cur.fetchall()
                
                logger.info(f"Found {len(duplicates)} duplicate user groups")
                
                for email, location_id, count in duplicates:
                    logger.info(f"Processing duplicates for {email} in location {location_id} ({count} duplicates)")
                    
                    # Keep the newest user and delete the rest
                    cur.execute("""
                        DELETE FROM public.users 
                        WHERE id NOT IN (
                            SELECT MAX(id) 
                            FROM public.users 
                            WHERE email = %s AND location_id = %s
                        ) 
                        AND email = %s AND location_id = %s;
                    """, (email, location_id, email, location_id))
                    
                    deleted_count = cur.rowcount
                    conn.commit()
                    logger.info(f"Deleted {deleted_count} duplicates for {email} in location {location_id}")
                
                return len(duplicates)
                
        except Exception as e:
            logger.error(f"Error cleaning up duplicates: {e}")
            conn.rollback()
            return 0
        finally:
            conn.close()
    return 0

if __name__ == "__main__":
    print("Starting duplicate cleanup...")
    removed_count = cleanup_duplicates()
    print(f"Cleanup completed. Removed duplicates from {removed_count} user groups.")