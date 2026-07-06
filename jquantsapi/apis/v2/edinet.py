from __future__ import annotations

from typing import Any

import pandas as pd  # type: ignore

from jquantsapi import constants
from jquantsapi.apis.base import BaseApi, SupportsRequest


def _build_edinet_params(
    *,
    edinet_code: str,
    code: str,
    date_yyyymmdd: str,
) -> dict[str, Any]:
    if edinet_code and code:
        raise ValueError(
            "edinet_code and code cannot be specified at the same time"
        )
    params: dict[str, Any] = {}
    if edinet_code:
        params["edinet_code"] = edinet_code
    if code:
        params["code"] = code
    if date_yyyymmdd:
        params["date"] = date_yyyymmdd
    return params


class EdinetMajorShareholdersApiV2(BaseApi):
    """
    v2 の大株主状況（EDINET）API (`/edinet/major-shareholders`) のラッパークラス。
    """

    name = "edinet_major_shareholders"
    version = "v2"

    def execute(
        self,
        client: SupportsRequest,
        *,
        edinet_code: str = "",
        code: str = "",
        date_yyyymmdd: str = "",
        **kwargs: Any,
    ) -> pd.DataFrame:
        """
        `/edinet/major-shareholders` を実行し、書類単位の大株主データを DataFrame で返す。

        1 行 = 1 有価証券報告書。`Hldrs` 列には大株主レコード（`list[dict]`）が
        ネストされたまま入るため、明細レベルで扱いたい場合は
        `pd.json_normalize(df["Hldrs"])` 等で展開してください。
        """
        params = _build_edinet_params(
            edinet_code=edinet_code, code=code, date_yyyymmdd=date_yyyymmdd
        )

        all_data = client._get_paginated(  # type: ignore[attr-defined]
            "/edinet/major-shareholders",
            params=params,
        )

        cols = constants.EDINET_MAJOR_SHAREHOLDERS_COLUMNS_V2
        if not all_data:
            return pd.DataFrame(columns=cols)

        df = pd.DataFrame.from_records(all_data)
        for col in ("SubDate", "PerSt", "PerEn"):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        sort_cols = [c for c in ["SubDate", "Code", "DocId"] if c in df.columns]
        if sort_cols:
            df.sort_values(sort_cols, inplace=True)
        return df[cols].reset_index(drop=True)


class EdinetCrossShareholdingsApiV2(BaseApi):
    """
    v2 の政策保有株式（EDINET）API (`/edinet/cross-shareholdings`) のラッパークラス。
    """

    name = "edinet_cross_shareholdings"
    version = "v2"

    def execute(
        self,
        client: SupportsRequest,
        *,
        edinet_code: str = "",
        code: str = "",
        date_yyyymmdd: str = "",
        **kwargs: Any,
    ) -> pd.DataFrame:
        """
        `/edinet/cross-shareholdings` を実行し、書類単位の政策保有株式データを
        DataFrame で返す。

        1 行 = 1 有価証券報告書。`Report` / `Largest` / `SecondLargest` 列には
        保有主体ブロック（`dict`。未該当の場合は `None`）が、その内側の
        `Spec` / `Deem` には銘柄明細（`list[dict]`）がネストされたまま入る。
        """
        params = _build_edinet_params(
            edinet_code=edinet_code, code=code, date_yyyymmdd=date_yyyymmdd
        )

        all_data = client._get_paginated(  # type: ignore[attr-defined]
            "/edinet/cross-shareholdings",
            params=params,
        )

        cols = constants.EDINET_CROSS_SHAREHOLDINGS_COLUMNS_V2
        if not all_data:
            return pd.DataFrame(columns=cols)

        df = pd.DataFrame.from_records(all_data)
        for col in ("SubDate", "PerSt", "PerEn"):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        sort_cols = [c for c in ["SubDate", "Code", "DocId"] if c in df.columns]
        if sort_cols:
            df.sort_values(sort_cols, inplace=True)
        return df[cols].reset_index(drop=True)
