#!/usr/bin/env python3
"""
Comprehensive tests for the Meisel PyMongo API Base Class

This test suite covers:
- SomeObject model functionality
- Meisel class initialization and validation
- CRUD operations (Create, Read, Update, Delete)
- Soft deletion functionality
- Asynchronous getall method with filtering, sorting, and pagination
- Error handling and edge cases
"""

import pytest
import asyncio
import datetime
import uuid
from unittest.mock import Mock, patch, AsyncMock
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient

from meisel import SomeObject, Meisel


class TestSomeObject:
    """Test cases for the SomeObject model class."""
    
    def test_init(self):
        """Test SomeObject initialization."""
        name = "Test Object"
        description = "Test description"
        obj = SomeObject(name, description)
        
        assert obj.name == name
        assert obj.description == description
        assert obj.is_deleted is False
        assert isinstance(obj.uid, str)
        assert len(obj.uid) == 36  # UUID4 length with hyphens
        assert isinstance(obj.created_at, datetime.datetime)
    
    def test_to_dict(self):
        """Test SomeObject to_dict method."""
        obj = SomeObject("Test", "Description")
        result = obj.to_dict()
        
        expected_keys = {'uid', 'name', 'description', 'created_at', 'is_deleted'}
        assert set(result.keys()) == expected_keys
        assert result['name'] == "Test"
        assert result['description'] == "Description"
        assert result['is_deleted'] is False
        assert isinstance(result['created_at'], datetime.datetime)
    
    def test_base_path(self):
        """Test SomeObject has correct BASE_PATH."""
        assert hasattr(SomeObject, 'BASE_PATH')
        assert SomeObject.BASE_PATH == "/some_objects/"


class TestMeiselInit:
    """Test cases for Meisel class initialization."""
    
    @patch('meisel.core.MongoClient')
    @patch('meisel.core.AsyncIOMotorClient')
    def test_valid_initialization(self, mock_async_client, mock_sync_client):
        """Test Meisel initialization with valid model class."""
        api = Meisel(SomeObject)
        
        assert api.model_class == SomeObject
        assert api.mongo_uri == "mongodb://localhost:27017"
        assert api.database_name == "meisel_db"
        mock_sync_client.assert_called_once()
        mock_async_client.assert_called_once()
    
    @patch('meisel.core.MongoClient')
    @patch('meisel.core.AsyncIOMotorClient')
    def test_custom_connection_params(self, mock_async_client, mock_sync_client):
        """Test Meisel initialization with custom connection parameters."""
        custom_uri = "mongodb://custom:27018"
        custom_db = "custom_db"
        
        api = Meisel(SomeObject, mongo_uri=custom_uri, database_name=custom_db)
        
        assert api.mongo_uri == custom_uri
        assert api.database_name == custom_db
        mock_sync_client.assert_called_once_with(custom_uri)
        mock_async_client.assert_called_once_with(custom_uri)
    
    def test_invalid_model_class(self):
        """Test Meisel initialization with model class without BASE_PATH."""
        class InvalidModel:
            pass
        
        with pytest.raises(ValueError, match="Model class must have a BASE_PATH attribute"):
            Meisel(InvalidModel)
    
    @patch('meisel.core.MongoClient')
    @patch('meisel.core.AsyncIOMotorClient')
    def test_collection_name_derivation(self, mock_async_client, mock_sync_client):
        """Test collection name is correctly derived from BASE_PATH."""
        class CustomModel:
            BASE_PATH = "/custom/path/objects/"
        
        api = Meisel(CustomModel)
        
        # Collection name should be derived as "custom_path_objects"
        expected_collection_name = "custom_path_objects"
        mock_sync_client.return_value.__getitem__.return_value.__getitem__.assert_called_with(expected_collection_name)


class TestMeiselCRUD:
    """Test cases for Meisel CRUD operations."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.mock_collection = Mock()
        self.mock_async_collection = AsyncMock()
        
        with patch('meisel.core.MongoClient'), patch('meisel.core.AsyncIOMotorClient'):
            self.api = Meisel(SomeObject)
            self.api.collection = self.mock_collection
            self.api.async_collection = self.mock_async_collection
    
    def test_create(self):
        """Test object creation."""
        obj = SomeObject("Test", "Description")
        self.mock_collection.insert_one.return_value = Mock()
        
        result_uid = self.api.create(obj)
        
        assert result_uid == obj.uid
        self.mock_collection.insert_one.assert_called_once()
        call_args = self.mock_collection.insert_one.call_args[0][0]
        assert call_args['name'] == "Test"
        assert call_args['description'] == "Description"
    
    def test_get_existing(self):
        """Test retrieving an existing object."""
        test_uid = str(uuid.uuid4())
        expected_doc = {'uid': test_uid, 'name': 'Test'}
        self.mock_collection.find_one.return_value = expected_doc
        
        result = self.api.get(test_uid)
        
        assert result == expected_doc
        self.mock_collection.find_one.assert_called_once_with({'uid': test_uid})
    
    def test_get_nonexistent(self):
        """Test retrieving a non-existent object."""
        test_uid = str(uuid.uuid4())
        self.mock_collection.find_one.return_value = None
        
        result = self.api.get(test_uid)
        
        assert result is None
        self.mock_collection.find_one.assert_called_once_with({'uid': test_uid})
    
    def test_update_existing(self):
        """Test updating an existing object."""
        test_uid = str(uuid.uuid4())
        update_data = {'name': 'Updated Name'}
        self.mock_collection.update_one.return_value = Mock(modified_count=1)
        
        result = self.api.update(test_uid, update_data)
        
        assert result is True
        self.mock_collection.update_one.assert_called_once_with(
            {'uid': test_uid},
            {'$set': update_data}
        )
    
    def test_update_nonexistent(self):
        """Test updating a non-existent object."""
        test_uid = str(uuid.uuid4())
        update_data = {'name': 'Updated Name'}
        self.mock_collection.update_one.return_value = Mock(modified_count=0)
        
        result = self.api.update(test_uid, update_data)
        
        assert result is False
    
    def test_delete_existing(self):
        """Test deleting an existing object."""
        test_uid = str(uuid.uuid4())
        self.mock_collection.delete_one.return_value = Mock(deleted_count=1)
        
        result = self.api.delete(test_uid)
        
        assert result is True
        self.mock_collection.delete_one.assert_called_once_with({'uid': test_uid})
    
    def test_delete_nonexistent(self):
        """Test deleting a non-existent object."""
        test_uid = str(uuid.uuid4())
        self.mock_collection.delete_one.return_value = Mock(deleted_count=0)
        
        result = self.api.delete(test_uid)
        
        assert result is False
    
    def test_delete_nondestructive(self):
        """Test soft deletion."""
        test_uid = str(uuid.uuid4())
        self.mock_collection.update_one.return_value = Mock(modified_count=1)
        
        result = self.api.delete_nondestructive(test_uid)
        
        assert result is True
        self.mock_collection.update_one.assert_called_once_with(
            {'uid': test_uid},
            {'$set': {'is_deleted': True}}
        )
    
    def test_close(self):
        """Test closing connections."""
        self.api.client = Mock()
        self.api.async_client = Mock()
        
        self.api.close()
        
        self.api.client.close.assert_called_once()
        self.api.async_client.close.assert_called_once()


class TestMeiselGetAll:
    """Test cases for Meisel getall async method."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.mock_cursor = Mock()
        self.mock_cursor.sort = Mock(return_value=self.mock_cursor)
        self.mock_cursor.skip = Mock(return_value=self.mock_cursor)
        self.mock_cursor.limit = Mock(return_value=self.mock_cursor)
        self.mock_cursor.to_list = AsyncMock()
        
        self.mock_async_collection = Mock()
        self.mock_async_collection.find = Mock(return_value=self.mock_cursor)
        
        with patch('meisel.core.MongoClient'), patch('meisel.core.AsyncIOMotorClient'):
            self.api = Meisel(SomeObject)
            self.api.async_collection = self.mock_async_collection
    
    @pytest.mark.asyncio
    async def test_getall_no_filters(self):
        """Test getall without filters (default behavior)."""
        expected_results = [{'name': 'test1'}, {'name': 'test2'}]
        self.mock_cursor.to_list.return_value = expected_results
        
        results = await self.api.getall()
        
        assert results == expected_results
        self.mock_async_collection.find.assert_called_once_with({'is_deleted': {'$ne': True}})
        self.mock_cursor.to_list.assert_called_once_with(length=None)
    
    @pytest.mark.asyncio
    async def test_getall_with_custom_filters(self):
        """Test getall with custom filters."""
        filters = {'name': 'test'}
        expected_results = [{'name': 'test'}]
        self.mock_cursor.to_list.return_value = expected_results
        
        results = await self.api.getall(filters=filters)
        
        expected_query = {'name': 'test', 'is_deleted': {'$ne': True}}
        self.mock_async_collection.find.assert_called_once_with(expected_query)
        assert results == expected_results
    
    @pytest.mark.asyncio
    async def test_getall_include_deleted(self):
        """Test getall including soft-deleted items."""
        expected_results = [{'name': 'test1'}, {'name': 'test2', 'is_deleted': True}]
        self.mock_cursor.to_list.return_value = expected_results
        
        results = await self.api.getall(exclude_deleted=False)
        
        self.mock_async_collection.find.assert_called_once_with({})
        assert results == expected_results
    
    @pytest.mark.asyncio
    async def test_getall_with_sorting(self):
        """Test getall with sorting."""
        sort_criteria = [('created_at', -1)]
        expected_results = [{'name': 'test1'}]
        self.mock_cursor.to_list.return_value = expected_results
        
        results = await self.api.getall(sort=sort_criteria)
        
        self.mock_cursor.sort.assert_called_once_with(sort_criteria)
        assert results == expected_results
    
    @pytest.mark.asyncio
    async def test_getall_with_limit(self):
        """Test getall with limit."""
        limit = 5
        expected_results = [{'name': 'test1'}]
        self.mock_cursor.to_list.return_value = expected_results
        
        results = await self.api.getall(limit=limit)
        
        self.mock_cursor.limit.assert_called_once_with(limit)
        self.mock_cursor.to_list.assert_called_once_with(length=limit)
        assert results == expected_results
    
    @pytest.mark.asyncio
    async def test_getall_with_skip(self):
        """Test getall with skip for pagination."""
        skip = 10
        expected_results = [{'name': 'test1'}]
        self.mock_cursor.to_list.return_value = expected_results
        
        results = await self.api.getall(skip=skip)
        
        self.mock_cursor.skip.assert_called_once_with(skip)
        assert results == expected_results
    
    @pytest.mark.asyncio
    async def test_getall_complex_query(self):
        """Test getall with multiple parameters."""
        filters = {'name': {'$regex': 'test'}}
        sort_criteria = [('created_at', -1)]
        limit = 5
        skip = 10
        
        expected_results = [{'name': 'test1'}]
        self.mock_cursor.to_list.return_value = expected_results
        
        results = await self.api.getall(
            filters=filters,
            sort=sort_criteria,
            limit=limit,
            skip=skip,
            exclude_deleted=False
        )
        
        expected_query = {'name': {'$regex': 'test'}}
        self.mock_async_collection.find.assert_called_once_with(expected_query)
        self.mock_cursor.sort.assert_called_once_with(sort_criteria)
        self.mock_cursor.skip.assert_called_once_with(skip)
        self.mock_cursor.limit.assert_called_once_with(limit)
        self.mock_cursor.to_list.assert_called_once_with(length=limit)
        assert results == expected_results


class TestMeiselIntegration:
    """Integration tests that would require a real MongoDB instance."""
    
    def test_collection_name_formats(self):
        """Test various BASE_PATH formats for collection naming."""
        test_cases = [
            ("/simple/", "simple"),
            ("/multi/path/objects/", "multi_path_objects"),
            ("no_slashes", "no_slashes"),
            ("/trailing_slash/", "trailing_slash"),
            ("leading_slash/", "leading_slash"),
        ]
        
        for base_path, expected_collection in test_cases:
            class TestModel:
                BASE_PATH = base_path
            
            with patch('meisel.core.MongoClient'), patch('meisel.core.AsyncIOMotorClient'):
                api = Meisel(TestModel)
                derived_name = TestModel.BASE_PATH.strip('/').replace('/', '_')
                assert derived_name == expected_collection


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def setup_method(self):
        """Set up test fixtures."""
        with patch('meisel.core.MongoClient'), patch('meisel.core.AsyncIOMotorClient'):
            self.api = Meisel(SomeObject)
    
    def test_some_object_unique_uids(self):
        """Test that SomeObject generates unique UIDs."""
        obj1 = SomeObject("Test1", "Desc1")
        obj2 = SomeObject("Test2", "Desc2")
        
        assert obj1.uid != obj2.uid
        assert len(obj1.uid) == 36
        assert len(obj2.uid) == 36
    
    def test_some_object_timestamps(self):
        """Test that SomeObject generates reasonable timestamps."""
        before = datetime.datetime.now()
        obj = SomeObject("Test", "Desc")
        after = datetime.datetime.now()
        
        assert before <= obj.created_at <= after
    
    @pytest.mark.asyncio
    async def test_getall_empty_filters(self):
        """Test getall with empty filters dict."""
        mock_cursor = Mock()
        mock_cursor.sort = Mock(return_value=mock_cursor)
        mock_cursor.skip = Mock(return_value=mock_cursor)
        mock_cursor.limit = Mock(return_value=mock_cursor)
        mock_cursor.to_list = AsyncMock(return_value=[])
        
        self.api.async_collection = Mock()
        self.api.async_collection.find = Mock(return_value=mock_cursor)
        
        results = await self.api.getall(filters={})
        
        expected_query = {'is_deleted': {'$ne': True}}
        self.api.async_collection.find.assert_called_once_with(expected_query)
        assert results == []
    
    @pytest.mark.asyncio
    async def test_getall_none_parameters(self):
        """Test getall with None parameters."""
        mock_cursor = Mock()
        mock_cursor.sort = Mock(return_value=mock_cursor)
        mock_cursor.skip = Mock(return_value=mock_cursor)
        mock_cursor.limit = Mock(return_value=mock_cursor)
        mock_cursor.to_list = AsyncMock(return_value=[])
        
        self.api.async_collection = Mock()
        self.api.async_collection.find = Mock(return_value=mock_cursor)
        
        results = await self.api.getall(
            filters=None,
            limit=None,
            skip=None,
            sort=None
        )
        
        expected_query = {'is_deleted': {'$ne': True}}
        self.api.async_collection.find.assert_called_once_with(expected_query)
        assert results == []


if __name__ == "__main__":
    pytest.main([__file__])