from sqlalchemy import func, select

async def paginate(db, model, page: int = 1, limit: int = 10, filters=None):

    query = select(model)

    # apply filters
    if filters:
        query = query.where(*filters)

    # total count (correct way)
    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar()

    # data query
    result = await db.execute(
        query.offset((page - 1) * limit).limit(limit)
    )

    items = result.scalars().all()

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total // limit) + (1 if total % limit else 0),
        "data": items
    }