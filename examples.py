#!/usr/bin/env python3
"""
Example usage of the Meisel PyMongo API Base Class

This script demonstrates all functionality of the Meisel API including:
- Creating and saving objects
- Retrieving objects
- Updating objects
- Non-destructive (soft) deletion
- Permanent deletion
- Asynchronous bulk retrieval with filtering
"""

import asyncio
import datetime
from meisel import SomeObject, Meisel


async def async_demo():
    """
    Asynchronous demonstration of the getall functionality.
    """
    print("\n=== Async GetAll Demonstration ===")
    
    # Initialize the API manager
    api = Meisel(SomeObject)
    
    # Create multiple test objects for demonstration
    print("\n1. Creating multiple test objects...")
    test_objects = [
        SomeObject("Object Alpha", "First test object"),
        SomeObject("Object Beta", "Second test object"), 
        SomeObject("Object Gamma", "Third test object"),
        SomeObject("Object Delta", "Fourth test object"),
        SomeObject("Special Item", "A special object for filtering")
    ]
    
    created_uids = []
    for obj in test_objects:
        uid = api.create(obj)
        created_uids.append(uid)
        print(f"   Created: {obj.name} (UID: {uid[:8]}...)")
    
    # Soft delete one object
    api.delete_nondestructive(created_uids[2])
    print(f"   Soft deleted: {test_objects[2].name}")
    
    # Demonstrate getall functionality
    print("\n2. Testing getall method...")
    
    # Get all active objects (excluding soft-deleted)
    print("\n   a) All active objects:")
    all_active = await api.getall()
    for obj in all_active:
        print(f"      - {obj['name']}: {obj['description']} (deleted: {obj['is_deleted']})")
    
    # Get all objects including soft-deleted
    print("\n   b) All objects (including soft-deleted):")
    all_objects = await api.getall(exclude_deleted=False)
    for obj in all_objects:
        print(f"      - {obj['name']}: {obj['description']} (deleted: {obj['is_deleted']})")
    
    # Filter by name pattern
    print("\n   c) Objects with 'Object' in name:")
    filtered = await api.getall(filters={'name': {'$regex': 'Object'}})
    for obj in filtered:
        print(f"      - {obj['name']}: {obj['description']}")
    
    # Get with limit and sorting
    print("\n   d) Latest 2 objects (sorted by creation date):")
    latest = await api.getall(sort=[('created_at', -1)], limit=2)
    for obj in latest:
        print(f"      - {obj['name']}: {obj['created_at']}")
    
    # Get specific object by exact name match
    print("\n   e) Exact name match for 'Special Item':")
    special = await api.getall(filters={'name': 'Special Item'})
    for obj in special:
        print(f"      - {obj['name']}: {obj['description']}")
    
    # Demonstrate pagination with skip
    print("\n   f) Pagination example (skip first 2, limit 2):")
    paginated = await api.getall(skip=2, limit=2, sort=[('created_at', 1)])
    for obj in paginated:
        print(f"      - {obj['name']}: {obj['created_at']}")
    
    # Clean up test data
    print("\n3. Cleaning up test data...")
    for uid in created_uids:
        api.delete(uid)
    print("   Test objects deleted.")
    
    api.close()
    print("   Database connections closed.")


def sync_demo():
    """
    Synchronous demonstration of basic CRUD operations.
    """
    print("=== Meisel PyMongo API Base Class Demonstration ===")
    
    # Initialize the API manager with SomeObject model
    print("\n1. Initializing Meisel API manager...")
    api = Meisel(SomeObject)
    print(f"   Connected to collection: {api.collection.name}")
    
    # Create and save a new SomeObject
    print("\n2. Creating and saving a new SomeObject...")
    obj1 = SomeObject("Test Object", "This is a test object for demonstration")
    uid1 = api.create(obj1)
    print(f"   Created object with UID: {uid1}")
    
    # Retrieve the created object
    print("\n3. Retrieving the created object...")
    retrieved_obj = api.get(uid1)
    if retrieved_obj:
        print(f"   Retrieved: {retrieved_obj['name']} - {retrieved_obj['description']}")
        print(f"   Created at: {retrieved_obj['created_at']}")
        print(f"   Is deleted: {retrieved_obj['is_deleted']}")
    
    # Update the object
    print("\n4. Updating the object...")
    update_data = {
        'description': 'Updated description for the test object',
        'updated_at': datetime.datetime.utcnow()
    }
    updated = api.update(uid1, update_data)
    print(f"   Update successful: {updated}")
    
    # Verify the update
    updated_obj = api.get(uid1)
    if updated_obj:
        print(f"   Updated description: {updated_obj['description']}")
    
    # Perform a non-destructive delete
    print("\n5. Performing non-destructive (soft) delete...")
    soft_deleted = api.delete_nondestructive(uid1)
    print(f"   Soft delete successful: {soft_deleted}")
    
    # Verify soft deletion
    soft_deleted_obj = api.get(uid1)
    if soft_deleted_obj:
        print(f"   Object still exists but is_deleted: {soft_deleted_obj['is_deleted']}")
    
    # Create another object for permanent deletion demo
    print("\n6. Creating another object for permanent deletion demo...")
    obj2 = SomeObject("Object to Delete", "This object will be permanently deleted")
    uid2 = api.create(obj2)
    print(f"   Created object with UID: {uid2}")
    
    # Perform permanent deletion
    print("\n7. Performing permanent delete...")
    permanently_deleted = api.delete(uid2)
    print(f"   Permanent delete successful: {permanently_deleted}")
    
    # Verify permanent deletion
    deleted_obj = api.get(uid2)
    print(f"   Object exists after deletion: {deleted_obj is not None}")
    
    # Clean up
    print("\n8. Cleaning up...")
    api.delete(uid1)  # Remove the first object completely
    api.close()
    print("   Database connection closed.")
    
    print("\n=== Synchronous Demonstration Complete ===")


def main():
    """
    Main function to run both synchronous and asynchronous demonstrations.
    """
    try:
        # Run synchronous demo first
        sync_demo()
        
        # Run the async demonstration
        asyncio.run(async_demo())
        
        print("\n=== All Demonstrations Complete ===")
        
    except Exception as e:
        print(f"\nError during demonstration: {e}")
        print("Make sure MongoDB is running on localhost:27017")
        print("You can start MongoDB with: mongod --dbpath /path/to/your/db")


if __name__ == "__main__":
    main()