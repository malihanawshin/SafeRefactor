def process_data(data):
    # This function is designed to have high Cyclomatic Complexity (CC)
    result = []
    if data:
        for item in data:
            if item.get('active'):
                if item['value'] > 10:
                    if item['type'] == 'A':
                        result.append(item['value'] * 2)
                    elif item['type'] == 'B':
                        if item['status'] == 'urgent':
                            result.append(item['value'] * 3)
                        else:
                            result.append(item['value'] * 1.5)
                else:
                    if item['value'] < 0:
                        result.append(0)
                    else:
                        result.append(item['value'])
            else:
                continue
    return result

def simple_function():
    return "I am clean code"
