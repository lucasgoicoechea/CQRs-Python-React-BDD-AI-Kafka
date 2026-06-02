import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { App } from "./App";

describe("operator dashboard projection", () => {
  it("shows operator actions and delayed-order incident visibility", async () => {
    render(<App />);

    await waitFor(() => expect(screen.getByText("ORD-1048")).toBeInTheDocument());

    expect(screen.getByText("2 orders require operator attention")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Approve" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Ship" })).toBeInTheDocument();
  });
});
