import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"

def print_header(text):
    print("\n" + "="*70)
    print(f" {text}")
    print("="*70)

def test_health():
    print_header("🔍 TEST 1: Backend Health")
    try:
        r = requests.get(f"{BASE_URL}/health")
        print(f"✅ Status: {r.status_code}")
        print(f"✅ Response: {r.json()}")
        return True
    except:
        print("❌ Backend not running!")
        return False

def test_simple_coordination():
    print_header("👥 TEST 2: Simple Coordination (2 Users)")
    
    posts = [
        {"user_id": "user1", "content": "same content", "platform": "twitter", 
         "timestamp": datetime.now().isoformat()},
        {"user_id": "user2", "content": "same content", "platform": "twitter", 
         "timestamp": datetime.now().isoformat()}
    ]
    
    r = requests.post(f"{BASE_URL}/analyze/network", json={"posts": posts})
    data = r.json()
    
    print(f"✅ Status: {r.status_code}")
    print(f"📊 Users: {data['analysis']['metrics']['total_users']}")
    print(f"📊 Interactions: {data['analysis']['metrics']['total_interactions']}")
    print(f"📊 Graph Density: {data['analysis']['metrics']['graph_density']}")
    print(f"📊 Clusters Found: {len(data['analysis']['clusters'])}")
    
    if len(data['analysis']['clusters']) == 0:
        print("✅ CORRECT: No clusters with only 2 users")
    else:
        print("❌ ERROR: Should not have clusters with 2 users")
    
    return data

def test_coordinated_campaign():
    print_header("🚨 TEST 3: Coordinated Campaign (3+ Users)")
    
    base_time = datetime.now()
    posts = [
        # Bot1 - Twitter
        {"user_id": "bot1", "content": "Breaking: Election rigged! #StopTheSteal", 
         "platform": "twitter", "timestamp": base_time.isoformat()},
        # Bot2 - Twitter (same content, 1 min later)
        {"user_id": "bot2", "content": "Breaking: Election rigged! #StopTheSteal", 
         "platform": "twitter", "timestamp": (base_time + timedelta(minutes=1)).isoformat()},
        # Bot3 - Twitter (same content, 2 min later)
        {"user_id": "bot3", "content": "Breaking: Election rigged! #StopTheSteal", 
         "platform": "twitter", "timestamp": (base_time + timedelta(minutes=2)).isoformat()},
        # Bot1 - Facebook (cross-platform)
        {"user_id": "bot1", "content": "They stole the election!", 
         "platform": "facebook", "timestamp": (base_time + timedelta(minutes=3)).isoformat()},
        # Bot2 - Facebook (cross-platform)
        {"user_id": "bot2", "content": "They stole the election!", 
         "platform": "facebook", "timestamp": (base_time + timedelta(minutes=4)).isoformat()},
        # Bot4 - Another coordinated user
        {"user_id": "bot4", "content": "Breaking: Election rigged! #StopTheSteal", 
         "platform": "twitter", "timestamp": (base_time + timedelta(minutes=5)).isoformat()},
    ]
    
    r = requests.post(f"{BASE_URL}/analyze/network", json={"posts": posts})
    data = r.json()
    
    print(f"✅ Status: {r.status_code}")
    print(f"📊 Total Users: {data['analysis']['metrics']['total_users']}")
    print(f"📊 Total Interactions: {data['analysis']['metrics']['total_interactions']}")
    print(f"📊 Graph Density: {data['analysis']['metrics']['graph_density']}")
    print(f"📊 Clusters Found: {len(data['analysis']['clusters'])}")
    
    if len(data['analysis']['clusters']) > 0:
        cluster = data['analysis']['clusters'][0]
        print(f"\n🎯 CLUSTER DETECTED!")
        print(f"   - Size: {cluster['size']} users")
        print(f"   - Suspicion Score: {cluster['suspicion_score']}")
        print(f"   - Density: {cluster['density']}")
        print(f"   - Avg Degree: {cluster['avg_degree']}")
        
        if cluster['suspicion_score'] > 0.6:
            print("   ✅ HIGH confidence - Coordinated campaign detected!")
        elif cluster['suspicion_score'] > 0.4:
            print("   ⚠️ MEDIUM confidence - Possible coordination")
        else:
            print("   ❌ LOW confidence - Should be higher!")
    else:
        print("❌ No clusters detected - Network analysis may not be working!")
    
    return data

def test_normal_activity():
    print_header("🌳 TEST 4: Normal Activity (Should NOT detect)")
    
    posts = [
        {"user_id": "alice", "content": "Beautiful weather today! ☀️", 
         "platform": "twitter", "timestamp": datetime.now().isoformat()},
        {"user_id": "bob", "content": "Just finished my workout 💪", 
         "platform": "instagram", "timestamp": datetime.now().isoformat()},
        {"user_id": "charlie", "content": "Reading a great book 📚", 
         "platform": "facebook", "timestamp": datetime.now().isoformat()},
    ]
    
    r = requests.post(f"{BASE_URL}/analyze/network", json={"posts": posts})
    data = r.json()
    
    print(f"✅ Status: {r.status_code}")
    print(f"📊 Users: {data['analysis']['metrics']['total_users']}")
    print(f"📊 Interactions: {data['analysis']['metrics']['total_interactions']}")
    print(f"📊 Clusters Found: {len(data['analysis']['clusters'])}")
    
    if len(data['analysis']['clusters']) == 0:
        print("✅ CORRECT: Normal activity not flagged as coordination")
    else:
        print("❌ ERROR: False positive detected!")
    
    return data

def test_burst_activity():
    print_header("⚡ TEST 5: Burst Activity Detection")
    
    base_time = datetime.now()
    posts = []
    
    # 5 users posting within 30 seconds
    for i in range(5):
        posts.append({
            "user_id": f"burst_user_{i}",
            "content": "URGENT: Share this immediately!",
            "platform": "twitter",
            "timestamp": (base_time + timedelta(seconds=i*5)).isoformat()
        })
    
    r = requests.post(f"{BASE_URL}/analyze/network", json={"posts": posts})
    data = r.json()
    
    print(f"✅ Status: {r.status_code}")
    
    suspicious = data['analysis'].get('suspicious_activities', [])
    print(f"📊 Suspicious Activities: {len(suspicious)}")
    
    burst_detected = False
    for activity in suspicious:
        if activity['type'] == 'burst_activity':
            burst_detected = True
            print(f"✅ BURST ACTIVITY DETECTED: {activity['description']}")
            print(f"   Avg time between posts: {activity['avg_time_between_posts']}")
    
    if not burst_detected:
        print("❌ Burst activity not detected!")
    
    return data

def test_cross_platform():
    print_header("🔄 TEST 6: Cross-Platform Coordination")
    
    base_time = datetime.now()
    posts = [
        # Same user on multiple platforms
        {"user_id": "coordinator1", "content": "Join the protest tomorrow!", 
         "platform": "twitter", "timestamp": base_time.isoformat()},
        {"user_id": "coordinator1", "content": "Join the protest tomorrow!", 
         "platform": "facebook", "timestamp": (base_time + timedelta(minutes=1)).isoformat()},
        {"user_id": "coordinator1", "content": "Join the protest tomorrow!", 
         "platform": "instagram", "timestamp": (base_time + timedelta(minutes=2)).isoformat()},
        {"user_id": "coordinator2", "content": "Join the protest tomorrow!", 
         "platform": "twitter", "timestamp": (base_time + timedelta(minutes=3)).isoformat()},
    ]
    
    r = requests.post(f"{BASE_URL}/analyze/network", json={"posts": posts})
    data = r.json()
    
    print(f"✅ Status: {r.status_code}")
    print(f"📊 Users: {data['analysis']['metrics']['total_users']}")
    print(f"📊 Clusters: {len(data['analysis']['clusters'])}")
    
    if len(data['analysis']['clusters']) > 0:
        print("✅ Cross-platform coordination detected!")
    else:
        print("❌ Cross-platform coordination not detected!")
    
    return data

def print_summary(results):
    print_header("📋 NETWORK ANALYSIS STATUS SUMMARY")
    
    print("""
    ✅ NETWORK ANALYSIS IS WORKING IF:
    --------------------------------------------------
    """)
    
    checks = [
        ("Backend health check", results.get('health', False)),
        ("API responds to requests", results.get('api_works', False)),
        ("Detects coordination (3+ users)", results.get('coord_detected', False)),
        ("No false positives (normal activity)", results.get('no_false_positives', False)),
        ("Detects burst activity", results.get('burst_detected', False)),
        ("Detects cross-platform", results.get('cross_detected', False)),
    ]
    
    all_passed = True
    for check, passed in checks:
        if passed:
            print(f"   ✅ {check}")
        else:
            print(f"   ❌ {check}")
            all_passed = False
    
    print("\n" + "="*70)
    if all_passed:
        print("🎉🎉🎉 NETWORK ANALYSIS IS WORKING PERFECTLY! 🎉🎉🎉")
    else:
        print("⚠️  Some tests failed - check the output above")
    print("="*70)

if __name__ == "__main__":
    print_header("🕸️  NETWORK ANALYSIS COMPREHENSIVE TEST SUITE")
    print("Testing backend at:", BASE_URL)
    
    results = {}
    
    # Run tests
    results['health'] = test_health()
    if not results['health']:
        print("\n❌ Backend not running! Start with: python -m backend.run")
        exit()
    
    results['api_works'] = True
    
    # Test 2: Simple coordination
    simple_result = test_simple_coordination()
    
    # Test 3: Coordinated campaign
    coord_result = test_coordinated_campaign()
    results['coord_detected'] = len(coord_result['analysis']['clusters']) > 0
    
    # Test 4: Normal activity
    normal_result = test_normal_activity()
    results['no_false_positives'] = len(normal_result['analysis']['clusters']) == 0
    
    # Test 5: Burst activity
    burst_result = test_burst_activity()
    results['burst_detected'] = any(a['type'] == 'burst_activity' 
                                   for a in burst_result['analysis'].get('suspicious_activities', []))
    
    # Test 6: Cross-platform
    cross_result = test_cross_platform()
    results['cross_detected'] = len(cross_result['analysis']['clusters']) > 0
    
    # Print summary
    print_summary(results)