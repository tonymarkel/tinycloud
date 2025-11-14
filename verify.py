#!/usr/bin/env python3
"""
Quick test script to verify TinyCloud is working correctly
Run this after starting TinyCloud to verify all services are operational
"""

import requests
import sys
import time

BASE_URL = "http://localhost:8080"
COMPARTMENT_ID = "ocid1.compartment.oc1..tinycloud"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...", end=" ")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200 and response.json()["status"] == "healthy":
            print("✅ PASS")
            return True
        else:
            print("❌ FAIL")
            return False
    except Exception as e:
        print(f"❌ FAIL: {e}")
        return False


def test_compute():
    """Test compute service"""
    print("Testing compute service...", end=" ")
    try:
        # List shapes
        response = requests.get(
            f"{BASE_URL}/20160918/shapes",
            params={"compartmentId": COMPARTMENT_ID},
            timeout=5
        )
        if response.status_code == 200 and len(response.json()) > 0:
            print("✅ PASS")
            return True
        else:
            print("❌ FAIL")
            return False
    except Exception as e:
        print(f"❌ FAIL: {e}")
        return False


def test_objectstorage():
    """Test object storage service"""
    print("Testing object storage...", end=" ")
    try:
        # Create bucket
        response = requests.post(
            f"{BASE_URL}/n/tinycloud/b",
            json={
                "name": f"test-bucket-{int(time.time())}",
                "compartmentId": COMPARTMENT_ID
            },
            timeout=5
        )
        if response.status_code == 200:
            print("✅ PASS")
            return True
        else:
            print("❌ FAIL")
            return False
    except Exception as e:
        print(f"❌ FAIL: {e}")
        return False


def test_functions():
    """Test functions service"""
    print("Testing functions service...", end=" ")
    try:
        # List applications
        response = requests.get(
            f"{BASE_URL}/20181201/applications",
            params={"compartmentId": COMPARTMENT_ID},
            timeout=5
        )
        if response.status_code == 200:
            print("✅ PASS")
            return True
        else:
            print("❌ FAIL")
            return False
    except Exception as e:
        print(f"❌ FAIL: {e}")
        return False


def test_blockstorage():
    """Test block storage service"""
    print("Testing block storage...", end=" ")
    try:
        # List volumes
        response = requests.get(
            f"{BASE_URL}/20160918/volumes",
            params={"compartmentId": COMPARTMENT_ID},
            timeout=5
        )
        if response.status_code == 200:
            print("✅ PASS")
            return True
        else:
            print("❌ FAIL")
            return False
    except Exception as e:
        print(f"❌ FAIL: {e}")
        return False


def test_streaming():
    """Test streaming service"""
    print("Testing streaming service...", end=" ")
    try:
        # List streams
        response = requests.get(
            f"{BASE_URL}/20180418/streams",
            params={"compartmentId": COMPARTMENT_ID},
            timeout=5
        )
        if response.status_code == 200:
            print("✅ PASS")
            return True
        else:
            print("❌ FAIL")
            return False
    except Exception as e:
        print(f"❌ FAIL: {e}")
        return False


def test_vault():
    """Test vault service"""
    print("Testing vault service...", end=" ")
    try:
        # List vaults
        response = requests.get(
            f"{BASE_URL}/20180608/vaults",
            params={"compartmentId": COMPARTMENT_ID},
            timeout=5
        )
        if response.status_code == 200:
            print("✅ PASS")
            return True
        else:
            print("❌ FAIL")
            return False
    except Exception as e:
        print(f"❌ FAIL: {e}")
        return False


def test_identity():
    """Test identity service"""
    print("Testing identity service...", end=" ")
    try:
        # List users
        response = requests.get(
            f"{BASE_URL}/20160918/users",
            params={"compartmentId": COMPARTMENT_ID},
            timeout=5
        )
        if response.status_code == 200:
            print("✅ PASS")
            return True
        else:
            print("❌ FAIL")
            return False
    except Exception as e:
        print(f"❌ FAIL: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("TinyCloud Verification Test")
    print("=" * 60)
    print()
    
    tests = [
        test_health,
        test_compute,
        test_objectstorage,
        test_functions,
        test_blockstorage,
        test_streaming,
        test_vault,
        test_identity
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print()
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ All services are working correctly!")
        print("=" * 60)
        sys.exit(0)
    else:
        print("❌ Some services failed. Check the logs for details.")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
