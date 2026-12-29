# =========================================================================
# Copyright (C) 2016-2023 LOGPAI (https://github.com/logpai).
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# =========================================================================

import pandas as pd


def evaluate(groundtruth, parsedresult):
    """Evaluation function to benchmark log parsing accuracy

    Arguments
    ---------
        groundtruth : str
            file path of groundtruth structured csv file
        parsedresult : str
            file path of parsed structured csv file

    Returns
    -------
        f_measure : float
        accuracy : float
    """
    df_groundtruth = pd.read_csv(groundtruth)
    df_parsedlog = pd.read_csv(parsedresult)
    # Remove invalid groundtruth event Ids
    non_empty_log_ids = df_groundtruth[~df_groundtruth["EventId"].isnull()].index
    df_groundtruth = df_groundtruth.loc[non_empty_log_ids]
    df_parsedlog = df_parsedlog.loc[non_empty_log_ids]
    (precision, recall, f_measure, accuracy) = get_accuracy(
        df_groundtruth["EventId"], df_parsedlog["EventId"]
    )
    print(
        "Precision: {:.4f}, Recall: {:.4f}, F1_measure: {:.4f}, Parsing_Accuracy: {:.4f}".format(
            precision, recall, f_measure, accuracy
        )
    )
    return f_measure, accuracy


def get_accuracy(series_groundtruth, series_parsedlog, debug=False):
    """Compute accuracy metrics between log parsing results and ground truth

    Arguments
    ---------
        series_groundtruth : pandas.Series
            A sequence of groundtruth event Ids
        series_parsedlog : pandas.Series
            A sequence of parsed event Ids
        debug : bool, default False
            print error log messages when set to True

    Returns
    -------
        precision : float
        recall : float
        f_measure : float
        accuracy : float
    """
    # Count only observed template intersections. A dense cross-tabulation
    # would need one cell per possible pair of templates.
    events = pd.DataFrame({"parsed": series_parsedlog, "truth": series_groundtruth})
    overlaps = events.groupby(["parsed", "truth"], sort=False, observed=True).size()
    parsed_counts = series_parsedlog.value_counts().to_dict()
    truth_counts = series_groundtruth.value_counts().to_dict()

    def pairs(counts):
        return sum(n * (n - 1) // 2 for n in counts)

    real_pairs = pairs(truth_counts.values())
    parsed_pairs = pairs(parsed_counts.values())
    accurate_pairs = pairs(overlaps.tolist())
    accurate_events = 0
    if debug:
        matches = {}
    for (parsed_id, truth_id), count in overlaps.items():
        if debug:
            matches.setdefault(parsed_id, {})[truth_id] = count
        # The two clusters must coincide, not just share a majority.
        if count == parsed_counts[parsed_id] == truth_counts[truth_id]:
            accurate_events += count

    if debug:
        for parsed_id, count in parsed_counts.items():
            if count == 0:
                continue
            counts = matches.get(parsed_id, {})
            ids = sorted(counts, key=counts.get, reverse=True)
            if len(ids) == 1 and count == truth_counts[ids[0]]:
                continue
            print(
                "(parsed_eventId, groundtruth_eventId) =",
                (parsed_id, ids),
                "failed",
                count,
                "messages",
            )

    # A parser that only emits singletons predicts no positive pairs.
    precision = accurate_pairs / parsed_pairs if parsed_pairs else 0.0
    recall = accurate_pairs / real_pairs if real_pairs else 0.0
    total_pairs = parsed_pairs + real_pairs
    f_measure = 2 * accurate_pairs / total_pairs if total_pairs else 0.0
    accuracy = accurate_events / series_groundtruth.size if series_groundtruth.size else 0.0
    return precision, recall, f_measure, accuracy
