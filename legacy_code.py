def process_data(data):
    """
    Process the given data and return a list of processed values.
    
    :param data: A list of dictionaries containing 'active', 'value', 'type', and 'status' keys.
    :return: A list of processed values.
    """
    if not data:
        return []

    return [
        process_item(item)
        for item in data
        if item.get('active')
    ]


def process_item(item):
    """
    Process a single item and return its processed value.
    
    :param item: A dictionary containing 'active', 'value', 'type', and 'status' keys.
    :return: The processed value of the item.
    """
    if not item.get('active'):
        return None

    value = item['value']
    if value > 10:
        return process_value_over_10(item)
    else:
        return process_value_under_10(item)


def process_value_over_10(item):
    """
    Process a value greater than 10.
    
    :param item: A dictionary containing 'active', 'value', 'type', and 'status' keys.
    :return: The processed value of the item.
    """
    if item['type'] == 'A':
        return item['value'] * 2
    elif item['type'] == 'B':
        return process_status(item)


def process_status(item):
    """
    Process the status of a type B item.
    
    :param item: A dictionary containing 'active', 'value', 'type', and 'status' keys.
    :return: The processed value of the item.
    """
    if item['status'] == 'urgent':
        return item['value'] * 3
    else:
        return item['value'] * 1.5


def process_value_under_10(item):
    """
    Process a value less than or equal to 10.
    
    :param item: A dictionary containing 'active', 'value', 'type', and 'status' keys.
    :return: The processed value of the item.
    """
    if item['value'] < 0:
        return 0
    else:
        return item['value']

def simple_function():
    return "I am clean code"
