# 13. OPTIONAL VISION & VISUAL INTERVENTIONS: SELLABLE

## 1. Architectural Isolation
Visual evidence, image similarity, and virtual try-on previews are strictly supporting interventions. They:
- Do NOT block the primary commercial decision or transaction path.
- Are accessed exclusively through the `InterventionService` behind a `BaseVisionProvider` interface.
- Respect modest development hardware constraints (e.g. 4GB VRAM GPUs).

---

## 2. Vision Provider Interface

```python
class BaseVisionProvider(ABC):
    @abstractmethod
    async def extract_product_visual_features(self, image_bytes: bytes) -> dict:
        """Extract visual tags (color, style, category) for catalog indexing."""
        ...

    @abstractmethod
    async def generate_compatibility_preview(
        self,
        primary_image_url: str,
        complementary_image_url: str
    ) -> str:
        """Generates visual layout preview of bundled products."""
        ...
```

---

## 3. Graceful Fallbacks
If image processing fails or is disabled via `.env` (`VISION_ENABLED=false`), the system returns structured text-based product specifications without interrupting the checkout or decision flow.
