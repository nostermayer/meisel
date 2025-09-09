# Meisel

A powerful PyMongo API base class that provides both synchronous and asynchronous MongoDB operations with built-in CRUD functionality, soft deletion, and advanced querying capabilities.

## Features

- 🔄 **Dual Operation Modes**: Both synchronous and asynchronous MongoDB operations
- 📝 **Complete CRUD Operations**: Create, Read, Update, Delete with soft deletion support
- 🔍 **Advanced Querying**: Asynchronous bulk retrieval with filtering, sorting, and pagination
- 🛡️ **Type Safety**: Full type hints throughout the codebase
- 🧪 **Comprehensive Testing**: 28 test cases covering all functionality
- 📦 **Easy Integration**: Simple model class requirements with BASE_PATH attribute

## Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/meisel.git
cd meisel
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Model Definition

```python
from meisel import Meisel

class MyObject:
    BASE_PATH = "/my_objects/"
    
    def __init__(self, name: str, description: str):
        self.uid = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.created_at = datetime.datetime.now()
        self.is_deleted = False
    
    def to_dict(self):
        return {
            'uid': self.uid,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at,
            'is_deleted': self.is_deleted
        }
```

### Basic Usage

```python
import asyncio
from meisel import Meisel, SomeObject

# Initialize the API manager
api = Meisel(SomeObject)

# Create an object
obj = SomeObject("My Object", "A sample object")
uid = api.create(obj)

# Retrieve an object
retrieved = api.get(uid)

# Update an object
api.update(uid, {'description': 'Updated description'})

# Soft delete (sets is_deleted=True)
api.delete_nondestructive(uid)

# Permanent delete
api.delete(uid)

# Async bulk operations
async def bulk_operations():
    # Get all active objects
    all_objects = await api.getall()
    
    # Filter and sort
    filtered = await api.getall(
        filters={'name': {'$regex': 'pattern'}},
        sort=[('created_at', -1)],
        limit=10
    )
    
    # Pagination
    page_two = await api.getall(skip=10, limit=10)

# Run async operations
asyncio.run(bulk_operations())

# Clean up
api.close()
```

## Advanced Features

### Asynchronous Bulk Retrieval

The `getall()` method provides powerful asynchronous querying:

```python
# Get all active objects (excluding soft-deleted)
results = await api.getall()

# Custom MongoDB filters
results = await api.getall(filters={
    'name': {'$regex': 'test'},
    'created_at': {'$gte': datetime.datetime(2024, 1, 1)}
})

# Sorting and pagination
results = await api.getall(
    sort=[('created_at', -1), ('name', 1)],
    skip=20,
    limit=10
)

# Include soft-deleted items
all_items = await api.getall(exclude_deleted=False)
```

### Model Requirements

Your model class must:
1. Have a `BASE_PATH` class attribute (used for collection naming)
2. Implement a `to_dict()` method that returns a dictionary representation

Collection names are derived from `BASE_PATH`:
- `"/users/"` → `"users"`
- `"/blog/posts/"` → `"blog_posts"`
- `"/api/v1/objects/"` → `"api_v1_objects"`

## API Reference

### Meisel Class

#### Constructor
```python
Meisel(model_class, mongo_uri="mongodb://localhost:27017", database_name="meisel_db")
```

#### Synchronous Methods
- `create(obj)` → `str`: Insert object, returns UID
- `get(uid)` → `Optional[Dict]`: Retrieve by UID
- `update(uid, data)` → `bool`: Update object
- `delete(uid)` → `bool`: Permanent delete
- `delete_nondestructive(uid)` → `bool`: Soft delete
- `close()`: Close database connections

#### Asynchronous Methods
- `getall(filters=None, limit=None, skip=None, sort=None, exclude_deleted=True)` → `List[Dict]`: Bulk retrieval with filtering

## Development

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=meisel

# Run specific test class
pytest tests/test_meisel.py::TestMeiselCRUD -v
```

### Running Examples

```bash
python examples.py
```

## Dependencies

- **pymongo**: MongoDB driver for synchronous operations
- **motor**: Async MongoDB driver for asynchronous operations
- **pytest**: Testing framework
- **pytest-asyncio**: Async testing support

## Requirements

- Python 3.7+
- MongoDB 4.0+

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass (`pytest`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Changelog

### v1.0.0
- Initial release
- Synchronous CRUD operations
- Asynchronous bulk retrieval with filtering
- Comprehensive test suite
- Type hints throughout

## Support

If you encounter any issues or have questions, please [open an issue](https://github.com/your-username/meisel/issues) on GitHub.