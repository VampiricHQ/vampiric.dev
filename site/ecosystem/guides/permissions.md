Suppose a booking app lets members change their own reservations. Managers can review every reservation in their organization, but a manager must ask a colleague to approve their own booking. Vampiric Permissions lets one policy drive the list query, the approval button and the write.

## Describe what each role can do

There is no local setup prompt. Define the roles in your app and try the policy with two fictional members from different organizations before opening access.

Run `vamp add permissions` and open `app/permissions/vamp_permissions.blood`. The starter returns an empty rule list, so access begins closed. Replace it with a function that accepts a role decision from the current membership.

```blood
priv fn booking_rules(manager: bool) -> Vec<vamp_permissions.Rule> {
    let rules: Vec<vamp_permissions.Rule> = [
        .Allow("read", "booking", .Owned),
        .Allow("update", "booking", .Owned),
    ]
    if manager {
        rules.push(.Allow("read", "booking", .Tenant))
        rules.push(.Allow("approve", "booking", .Tenant))
        rules.push(.Deny("approve", "booking", .Owned))
    }
    rules
}
```

An explicit denial overrides a matching grant in either order. The manager can still edit their own booking. The approval restriction affects only `approve`.

## Scope the query first

Build the actor from the signed-in member's ID, current tenant and active status. Read both tenant and owner from stored records. Use server-controlled action and resource names.

Call `vamp_permissions.scope_for(actor, rules, "read", "booking")` before any count, list or individual lookup. Return no records for `.None`. Otherwise bind the scope's tenant ID and apply its ownership condition before pagination.

- `.Only(id)` selects that owner.
- `.Any` selects all positive owner IDs in the tenant.
- `.Except(id)` selects positive owner IDs in the tenant other than that ID.

Use `can` when deciding whether to show an action. Before saving, refresh the membership, load the record under the operation's scope and call `authorize`. Keep the same tenant and owner restrictions on the write.

## Test the manager policy

Put this test in your app's namespace alongside the policy and run `vamp test`.

```blood
test "managers can review their own bookings but need a second approver" {
    let actor = vamp_permissions.Actor { id: 7, tenant: 2, active: true }
    let rules = booking_rules(true)
    let mine = vamp_permissions.Record { tenant: 2, owner: 7 }
    let peer = vamp_permissions.Record { tenant: 2, owner: 8 }
    let away = vamp_permissions.Record { tenant: 3, owner: 8 }
    assert vamp_permissions.can(actor, rules, "read", "booking", mine)
    assert !vamp_permissions.can(actor, rules, "approve", "booking", mine)
    vamp_permissions.authorize(actor, rules, "approve", "booking", peer)?
    assert !vamp_permissions.can(actor, rules, "read", "booking", away)
}
```
