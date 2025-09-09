#!/usr/bin/env python3
"""
Meisel PyMongo API Base Class

This module provides a base class for MongoDB operations with support for both
synchronous and asynchronous operations, including bulk retrieval with filtering.
"""

import uuid
import datetime
from typing import Dict, Any, Optional, List, Union, Type
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection, AsyncIOMotorDatabase


class SomeObject:
    """
    A model class representing objects that can be stored in MongoDB.
    """
    
    BASE_PATH = "/some_objects/"
    
    def __init__(self, name: str, description: str):
        """
        Initialize a new SomeObject instance.
        
        Args:
            name: The name of the object
            description: A description for the object
        """
        self.uid = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.created_at = datetime.datetime.now()
        self.is_deleted = False
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the instance's attributes into a dictionary for MongoDB insertion.
        
        Returns:
            Dictionary representation of the object
        """
        return {
            'uid': self.uid,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at,
            'is_deleted': self.is_deleted
        }


class Meisel:
    """
    API base class/model manager for MongoDB operations.
    Provides CRUD operations for model classes with BASE_PATH attribute.
    Supports both synchronous and asynchronous operations.
    """
    
    def __init__(self, model_class: Type[Any], mongo_uri: str = "mongodb://localhost:27017", database_name: str = "meisel_db") -> None:
        """
        Initialize the Meisel API manager.
        
        Args:
            model_class: The model class to manage (must have BASE_PATH attribute)
            mongo_uri: MongoDB connection URI
            database_name: Name of the database to use
            
        Raises:
            ValueError: If model_class doesn't have BASE_PATH attribute
        """
        if not hasattr(model_class, 'BASE_PATH'):
            raise ValueError("Model class must have a BASE_PATH attribute")
        
        self.model_class: Type[Any] = model_class
        self.mongo_uri: str = mongo_uri
        self.database_name: str = database_name
        
        # Synchronous client and collection
        self.client: MongoClient = MongoClient(mongo_uri)
        self.database: Database = self.client[database_name]
        
        # Asynchronous client and collection
        self.async_client: AsyncIOMotorClient = AsyncIOMotorClient(mongo_uri)
        self.async_database: AsyncIOMotorDatabase = self.async_client[database_name]
        
        # Derive collection name from BASE_PATH (e.g., "/some_objects/" -> "some_objects")
        collection_name: str = model_class.BASE_PATH.strip('/').replace('/', '_')
        self.collection: Collection = self.database[collection_name]
        self.async_collection: AsyncIOMotorCollection = self.async_database[collection_name]
    
    def create(self, obj: Any) -> str:
        """
        Insert an object's dictionary representation into the database.
        
        Args:
            obj: Object instance with to_dict() method
            
        Returns:
            The UID of the inserted object
        """
        obj_dict = obj.to_dict()
        result = self.collection.insert_one(obj_dict)
        return obj_dict['uid']
    
    def get(self, uid: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a single document by its UID.
        
        Args:
            uid: Unique identifier of the object
            
        Returns:
            Document dictionary or None if not found
        """
        return self.collection.find_one({'uid': uid})
    
    def update(self, uid: str, data: Dict[str, Any]) -> bool:
        """
        Update an existing document based on its UID with the provided data.
        
        Args:
            uid: Unique identifier of the object
            data: Dictionary of fields to update
            
        Returns:
            True if document was updated, False otherwise
        """
        result = self.collection.update_one(
            {'uid': uid},
            {'$set': data}
        )
        return result.modified_count > 0
    
    def delete(self, uid: str) -> bool:
        """
        Permanently delete a document from the database based on its UID.
        
        Args:
            uid: Unique identifier of the object
            
        Returns:
            True if document was deleted, False otherwise
        """
        result = self.collection.delete_one({'uid': uid})
        return result.deleted_count > 0
    
    def delete_nondestructive(self, uid: str) -> bool:
        """
        Perform a soft delete by updating the is_deleted field to True.
        
        Args:
            uid: Unique identifier of the object
            
        Returns:
            True if document was soft-deleted, False otherwise
        """
        return self.update(uid, {'is_deleted': True})
    
    async def getall(self, 
                    filters: Optional[Dict[str, Any]] = None, 
                    limit: Optional[int] = None, 
                    skip: Optional[int] = None, 
                    sort: Optional[List[tuple]] = None,
                    exclude_deleted: bool = True) -> List[Dict[str, Any]]:
        """
        Asynchronously retrieve multiple documents with optional filtering.
        
        Args:
            filters: MongoDB query filters (e.g., {'name': 'test', 'is_deleted': False})
            limit: Maximum number of documents to return
            skip: Number of documents to skip (for pagination)
            sort: List of (field, direction) tuples for sorting (e.g., [('created_at', -1)])
            exclude_deleted: Whether to exclude soft-deleted documents
            
        Returns:
            List of document dictionaries
            
        Example:
            # Get all active objects
            results = await api.getall()
            
            # Get objects with specific name, sorted by creation date
            results = await api.getall(
                filters={'name': 'Test Object'}, 
                sort=[('created_at', -1)], 
                limit=10
            )
        """
        query = filters or {}
        
        # Add filter to exclude deleted items if requested
        if exclude_deleted:
            query['is_deleted'] = {'$ne': True}
        
        # Build the cursor
        cursor = self.async_collection.find(query)
        
        # Apply sorting if specified
        if sort:
            cursor = cursor.sort(sort)
        
        # Apply skip if specified
        if skip:
            cursor = cursor.skip(skip)
        
        # Apply limit if specified
        if limit:
            cursor = cursor.limit(limit)
        
        # Execute the query and return results
        results = await cursor.to_list(length=limit)
        return results
    
    def close(self) -> None:
        """Close the MongoDB connections."""
        self.client.close()
        self.async_client.close()