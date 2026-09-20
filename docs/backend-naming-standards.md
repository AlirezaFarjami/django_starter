# **Backend – Naming & Architecture Standards**

### *Django 5.2 + DRF + PostgreSQL Codebase Guidelines*

**Version 1.0 – December 2025**

---

## **1. Philosophy & Goals**

These naming conventions exist to guarantee:

* Consistency across all apps
* High readability and maintainability
* Clean separation of concerns
* Predictable architecture for new developers
* Strong IDE-based autocomplete
* Professional code quality aligning with modern Django & DRF standards

**Golden Rule:
→ Models use no suffix.
→ Everything else uses a clear ending suffix.**

---

# **2. Models**

### **Naming Rules**

* **No suffix (❌ no “Model”)**
* Singular nouns
* PascalCase

### ✔ Correct:

* `Memory`
* `Attachment`
* `MemoryMedia`
* `Comment`
* `User`
* `Circle`
* `Notification`
* `Reaction`

### ❌ Incorrect:

* `MemoryModel`
* `AttachmentModel`

### **Example:**

```python
class Memory(UuidMixin, models.Model): ...
```

---

# **3. Serializers**

### **Naming Rules**

* Always end with **Serializer**
* Mirror the model name

### ✔ Correct:

```
MemorySerializer
AttachmentSerializer
UserSerializer
```

### ❌ Incorrect:

```
MemorySer
MemorySchema
Memory
```

### Example:

```python
class MemorySerializer(serializers.ModelSerializer): ...
```

---

# **4. ViewSets / API Views**

### **Naming Rules**

* Must end with **ViewSet** (DRF convention)
* For non-ViewSet class-based views, end with **View**

### ✔ Correct:

```
MemoryViewSet
UserViewSet
AttachmentViewSet
```

### Example:

```python
class MemoryViewSet(ModelViewSet): ...
```

---

# **5. Services (Business Logic Layer)**

Services contain *non-ORM logic*, workflow operations, validation, and orchestration.

### **Naming Rules**

* End with **Service**
* Represent a business responsibility

### ✔ Correct:

```
MemoryService
MediaUploadService
OTPService
IdentifierService
```

### Example:

```python
class MemoryService:
    @classmethod
    def publish(cls, memory: Memory): ...
```

---

# **6. Selectors (Read-Only Query Layer)**

Selectors provide optimized, reusable **read operations**, isolating query logic.

### **Naming Rules**

* End with **Selector**

### ✔ Examples:

```
MemorySelector
FeedSelector
UserSelector
```

### Example:

```python
class MemorySelector:
    @staticmethod
    def get_user_memories(user_id):
        return Memory.objects.filter(user_id=user_id)
```

---

# **7. Permissions**

### **Naming Rules**

* End with **Permission**
* Start with logical condition (e.g. Is/Has/Can)

### ✔ Correct:

```
IsMemoryOwnerPermission
IsCircleAdminPermission
HasAccessPermission
```

### Example:

```python
class IsMemoryOwnerPermission(BasePermission): ...
```

---

# **8. Schemas / DTOs / API Representations**

These are for **non-DRF** schemas (e.g., Pydantic input/output, AI pipelines, or background tasks).

### **Naming Rules**

* End with **Schema** or **DTO**
* Use descriptive prefix (Input/Output/Create/Update)

### ✔ Correct:

```
MemoryInputSchema
UserPublicDTO
AttachmentUploadSchema
```

---

# **9. Storage Backends**

### **Naming Rules**

* End with **Storage**

### ✔ Examples:

```
MediaS3Storage
PublicS3Storage
PrivateS3Storage
```

### Example:

```python
class MediaS3Storage(S3Boto3Storage):
    location = "media"
```

---

# **10. Signals**

### **Naming Rules**

* Use verbs
* End with **handler** or **receiver**

### ✔ Examples:

```
create_memory_activity_handler
send_welcome_notification_handler
```

---

# **11. Apps**

### **Naming Rules**

* Lowercase
* Snake_case
* Represent domain area, not model name

### ✔ Good app names:

```
memories
users
media
notifications
circles
comments
auth
common
core
```

### ❌ Bad:

```
memory_app
utils2
backend_logic
```

---

# **12. Files & Modules**

### **Module Naming Rules**

* **snake_case**
* Short and descriptive

### Common module patterns:

```
models.py
serializers.py
views.py
viewsets.py
services.py
selectors.py
permissions.py
routers.py
schemas.py
validators.py
signals.py
tests/
```

---

# **13. Database Table Naming**

Django defaults are acceptable.

But if you override, use:

```
<appname>_<modelname>
```

Example:

```
memories_memory
users_user
media_memorymedia
```

---

# **14. Example Folder Structure**

```
/project
    /memories
        models.py          # Memory, MemoryMedia
        serializers.py      # MemorySerializer
        viewsets.py         # MemoryViewSet
        services.py         # MemoryService
        selectors.py        # MemorySelector
        permissions.py      # IsMemoryOwnerPermission
        routers.py
        tests/
    /users
        models.py
        serializers.py
        viewsets.py
        services.py
        selectors.py
        permissions.py
        tests/
    /media
        models.py
        storage_backends.py
        services.py
    /core
        mixins.py
        utils.py
        models.py
        constants.py
```

---

# **15. Additional Best Practices**

### **Use TextChoices for enums**

Consistent with “no Model suffix” and modern Django patterns.

### **Keep model methods lean**

Put logic into services.

### **Never access `.objects` directly in views**

Use Selectors or Services for business logic.

### **Prefer ViewSets over generic views**

Cleaner API structure.

### **Use meaningful naming everywhere**

No abbreviations, no unclear names.

---

# **16. Summary Table**

| Component      | Suffix       | Example                 |
| -------------- | ------------ | ----------------------- |
| **Model**      | ❌ none       | `Memory`                |
| **Serializer** | ✔ Serializer | `MemorySerializer`      |
| **ViewSet**    | ✔ ViewSet    | `MemoryViewSet`         |
| **Service**    | ✔ Service    | `MemoryService`         |
| **Selector**   | ✔ Selector   | `MemorySelector`        |
| **Permission** | ✔ Permission | `IsOwnerPermission`     |
| **Schema/DTO** | ✔ Schema/DTO | `MemoryOutputSchema`    |
| **Storage**    | ✔ Storage    | `MediaS3Storage`        |
| **Signals**    | ✔ handler    | `create_memory_handler` |
| **App names**  | lowercase    | `memories`, `users`     |

---

# **17. Footer**

**This document defines the official naming and architectural conventions for this backend.
All new modules, models, and features must follow this guideline.**

---

If you want, I can also generate:

✅ A **project directory template** you can copy into your repo
✅ A **PyCharm/VSCode template** for auto-generating Service/Selector files
✅ A **README.md** for contributors to follow the rules
Just tell me.
