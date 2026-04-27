'''
This file contains basic utility function that you can use.
'''

MAX_NUM_CLIENTS = 10


def make_message(msg_type, msg_format, message=None):
    '''
    This function can be used to format your message according
    to any one of the formats described in the documentation.
    msg_type defines type like join, disconnect etc.
    msg_format is either 1,2,3 or 4
    msg is remaining. 
    '''
    if msg_format == 2:
        return "%s" % (msg_type)
    if msg_format in [1, 3, 4]:
        return "%s %s" % (msg_type, message)
    return ""
def parse_join_message(data):
    '''
    Parse a join message and return the username.
    Returns None if not a valid join message.
    '''
    try:
        parts = data.decode().strip().split()
        if len(parts) == 2 and parts[0] == "join":
            return parts[1]
        return None
    except Exception:
        return None


def format_user_list(users):
    '''
    Format user list for response_users_list message.
    '''
    sorted_users = sorted(users)
    count = len(sorted_users)
    if count == 0:
        return "response_users_list 0"
    return f"response_users_list {count} {' '.join(sorted_users)}"


def parse_msg_command(parts):
    '''
    Parse a msg command and return (count, recipients, content).
    Returns None if invalid.
    '''
    try:
        if len(parts) < 3:
            return None
        count = int(parts[1])
        recipients = parts[2:2 + count]
        content = " ".join(parts[2 + count:])
        return (count, recipients, content)
    except (ValueError, IndexError):
        return None


def parse_file_command(parts):
    '''
    Parse a file command and return (count, recipients, filename, content).
    Returns None if invalid.
    '''
    try:
        if len(parts) < 3:
            return None
        count = int(parts[1])
        recipients = parts[2:2 + count]
        filename = parts[2 + count] if len(parts) > 2 + count else "unknown"
        content = " ".join(parts[3 + count:]) if len(parts) > 3 + count else ""
        return (count, recipients, filename, content)
    except (ValueError, IndexError):
        return None

def send_error_to_client(conn, error_type, make_msg_func):
    '''
    Send error message to client and return the display message.
    
    Args:
        conn: Socket connection to client
        error_type: Error type string (e.g., "err_server_full")
        make_msg_func: Reference to make_message function
    
    Returns:
        str: Human-readable error message for logging
    '''
    err_msg = make_msg_func(error_type, 2)
    if err_msg == "":
        err_msg = error_type
    try:
        conn.send(err_msg.encode())
    except Exception:
        pass
    # Map error types to exact expected output strings
    error_map = {
        "err_server_full": "server full",
        "err_username_unavailable": "username not available"
    }
    return error_map.get(error_type, error_type.replace("err_", "").replace("_", " "))
def try_add_client(clients_dict, username, conn, max_clients):
    '''
    Attempt to add client to clients dictionary atomically.
    
    Args:
        clients_dict: Dictionary of connected clients
        username: Username to add
        conn: Connection socket for this client
        max_clients: Maximum allowed clients
    
    Returns:
        tuple: (success: bool, error_type: str or None)
    '''
    if len(clients_dict) >= max_clients:
        return False, "err_server_full"
    if username in clients_dict:
        return False, "err_username_unavailable"
    clients_dict[username] = conn
    return True, None


def get_clients_snapshot(clients_dict):
    '''
    Create a thread-safe snapshot of clients dictionary.
    
    Args:
        clients_dict: Dictionary of connected clients
    
    Returns:
        dict: Shallow copy of clients dictionary
    '''
    return dict(clients_dict)


def remove_client_if_connected(clients_dict, username, is_connected):
    '''
    Remove client from dictionary if they were connected.
    
    Args:
        clients_dict: Dictionary of connected clients
        username: Username to remove
        is_connected: Whether client was successfully connected
    
    Returns:
        bool: True if client was removed, False otherwise
    '''
    if is_connected and username:
        if username in clients_dict:
            del clients_dict[username]
            return True
    return False


