# When to Mock

Mock at **system boundaries** only:

- External APIs (payment, email, etc.)
- Databases (sometimes - prefer test DB)
- Time/randomness
- File system (sometimes)

Don't mock:

- Your own classes/modules
- Internal collaborators
- Anything you control

## Keep boundary mocks aligned with the dependency

A mock at the right boundary can still drift from the real dependency. Verify the inputs, outputs, errors, and side effects that matter to the assertion against proportionate, independent evidence: version-appropriate documentation, types when they establish the behavior, a recorded response, or a contract check. A type that only describes a shape does not prove runtime behavior. Do not require live external calls, exhaustive simulation, or a contract test for every mock.

Label deliberate fault injection so an impossible response or failure is understood as a test stimulus, not supported dependency behavior. If you cannot verify a material part of the contract, state that uncertainty and keep conclusions within what the evidence establishes.

### Example: Axios 404 handling

Suppose `findCustomer` turns an Axios 404 into `null`:

```typescript
async function findCustomer(client, id) {
  try {
    const { data } = await client.get(`/customers/${id}`);
    return data ?? null;
  } catch (error) {
    if (error.response?.status === 404) return null;
    throw error;
  }
}
```

This test can pass without exercising that 404 handling:

```typescript
client.get.mockResolvedValue({ data: null });
await expect(findCustomer(client, "missing")).resolves.toBeNull();
```

Axios rejects responses outside 2xx by default, including 404, and makes the response available on the rejected error. Its `validateStatus` option can change that contract, so check the configured Axios version and client options ([Axios error handling](https://github.com/axios/axios/blob/v1.x/docs/pages/advanced/error-handling.md)). A mock matching that behavior makes removal of the 404 handling observable:

```typescript
client.get.mockRejectedValue({ response: { status: 404 } });
await expect(findCustomer(client, "missing")).resolves.toBeNull();
```

The first mock fabricates a successful `null` result and lets a false-positive test pass even if the 404 branch is absent. The second simulates the documented rejection path. If deliberately testing another failure mode, label it fault injection; do not present it as Axios's ordinary 404 behavior.

## Designing for Mockability

At system boundaries, design interfaces that are easy to mock:

**1. Use dependency injection**

Pass external dependencies in rather than creating them internally:

```typescript
// Easy to mock
function processPayment(order, paymentClient) {
  return paymentClient.charge(order.total);
}

// Hard to mock
function processPayment(order) {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

**2. Prefer SDK-style interfaces over generic fetchers**

Create specific functions for each external operation instead of one generic function with conditional logic:

```typescript
// GOOD: Each function is independently mockable
const api = {
  getUser: (id) => fetch(`/users/${id}`),
  getOrders: (userId) => fetch(`/users/${userId}/orders`),
  createOrder: (data) => fetch('/orders', { method: 'POST', body: data }),
};

// BAD: Mocking requires conditional logic inside the mock
const api = {
  fetch: (endpoint, options) => fetch(endpoint, options),
};
```

The SDK approach means:
- Each mock returns one specific shape
- No conditional logic in test setup
- Easier to see which endpoints a test exercises
- Type safety per endpoint
