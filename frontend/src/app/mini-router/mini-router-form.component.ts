import {
  Component,
  EventEmitter,
  inject,
  Input,
  OnChanges,
  OnInit,
  Output,
} from "@angular/core";
import {HttpErrorResponse} from "@angular/common/http";
import {
  FormControl,
  FormGroup,
  ReactiveFormsModule,
  Validators,
} from "@angular/forms";
import {finalize} from "rxjs/operators";
import {MiniRouter, MiniRouterService} from "../api";
import {NotificationService} from "../notification.service";
import {detailOf} from "../shared/http-error";
import {addressesOf, MAX_NUMBER, MIN_NEW_NUMBER, MIN_NUMBER} from "./addresses";
import {CONFIG_STATE_LABELS, MODEL_LABELS} from "./labels";
import {MiniRouterAddressesComponent} from "./mini-router-addresses.component";

const MAC_PATTERN = /^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$/;

// More than the 254 numbers, to load the whole fleet at once
const FLEET_LIMIT = 1000;

/** Free numbers grouped into ranges, e.g. [[2, 66], [68, 109]]. */
function freeRanges(taken: Set<number>): [number, number][] {
  const ranges: [number, number][] = [];
  for (let n = MIN_NEW_NUMBER; n <= MAX_NUMBER; n++) {
    if (taken.has(n)) continue;
    const last = ranges[ranges.length - 1];
    if (last && last[1] === n - 1) last[1] = n;
    else ranges.push([n, n]);
  }
  return ranges;
}

/** Creates a mini-router, or updates it when one is given. */
@Component({
  selector: "app-mini-router-form",
  imports: [ReactiveFormsModule, MiniRouterAddressesComponent],
  templateUrl: "./mini-router-form.component.html",
})
export class MiniRouterFormComponent implements OnInit, OnChanges {
  @Input() miniRouter?: MiniRouter;
  @Output() saved = new EventEmitter<MiniRouter>();

  readonly models = Object.entries(MODEL_LABELS);
  readonly configStates = Object.entries(CONFIG_STATE_LABELS);
  /** 1 is only kept by mini-routers created before it was reserved. */
  minNumber = MIN_NEW_NUMBER;
  readonly form = new FormGroup({
    hardwareMac: new FormControl("", {
      nonNullable: true,
      validators: [Validators.required, Validators.pattern(MAC_PATTERN)],
    }),
    number: new FormControl<number | null>(null, this.numberValidators()),
    model: new FormControl<MiniRouter.ModelEnum>("beryl_giga", {
      nonNullable: true,
    }),
    configState: new FormControl<MiniRouter.ConfigStateEnum>("not_pimped", {
      nonNullable: true,
    }),
    comment: new FormControl("", {nonNullable: true}),
  });
  readonly maxNumber = MAX_NUMBER;
  submitting = false;
  /** Number -> factory MAC of the other mini-routers, once loaded. */
  takenBy: Map<number, string> | null = null;
  freeRanges: [number, number][] = [];
  private fleet: MiniRouter[] = [];

  get firstFree(): number | null {
    return this.freeRanges[0]?.[0] ?? null;
  }

  /** Factory MAC of the other mini-router using the typed number. */
  get takenNumberMac(): string | null {
    const number = this.form.controls.number.value;
    return number != null ? (this.takenBy?.get(number) ?? null) : null;
  }

  get preview() {
    const number = this.form.controls.number;
    return number.value != null && number.valid
      ? addressesOf(number.value)
      : null;
  }

  private readonly miniRouterService = inject(MiniRouterService);
  private readonly notificationService = inject(NotificationService);

  ngOnInit(): void {
    this.miniRouterService.miniRouterGet(FLEET_LIMIT).subscribe({
      next: (miniRouters) => {
        this.fleet = miniRouters;
        this.computeTakenNumbers();
      },
      // Only a help: the backend still refuses a taken number
      error: () => (this.takenBy = null),
    });
  }

  /** The edited mini-router does not take its own number. */
  private computeTakenNumbers(): void {
    this.takenBy = new Map(
      this.fleet
        .filter((m) => m.number != null && m.id !== this.miniRouter?.id)
        .map((m) => [m.number!, m.hardwareMac]),
    );
    this.freeRanges = freeRanges(new Set(this.takenBy.keys()));
  }

  useNumber(number: number): void {
    this.form.controls.number.setValue(number);
    this.form.controls.number.markAsDirty();
  }

  private numberValidators() {
    return [
      Validators.min(this.minNumber),
      Validators.max(MAX_NUMBER),
      Validators.pattern(/^\d+$/),
    ];
  }

  ngOnChanges(): void {
    if (this.takenBy) this.computeTakenNumbers();
    this.minNumber = this.miniRouter?.id != null ? MIN_NUMBER : MIN_NEW_NUMBER;
    this.form.controls.number.setValidators(this.numberValidators());
    this.form.controls.number.updateValueAndValidity();
    if (this.miniRouter) {
      this.form.reset({
        hardwareMac: this.miniRouter.hardwareMac,
        number: this.miniRouter.number ?? null,
        model: this.miniRouter.model,
        configState: this.miniRouter.configState,
        comment: this.miniRouter.comment ?? "",
      });
    }
  }

  onSubmit(): void {
    if (this.form.invalid || this.submitting) return;
    const v = this.form.getRawValue();
    const body: MiniRouter = {
      hardwareMac: v.hardwareMac.trim(),
      number: v.number ?? null,
      model: v.model,
      configState: v.configState,
      comment: v.comment.trim() || null,
    };
    const request$ =
      this.miniRouter?.id != null
        ? this.miniRouterService.miniRouterIdPut(this.miniRouter.id, body)
        : this.miniRouterService.miniRouterPost(body);

    this.submitting = true;
    request$.pipe(finalize(() => (this.submitting = false))).subscribe({
      next: (miniRouter) => {
        this.notificationService.successNotification();
        this.saved.emit(miniRouter);
      },
      error: (error: HttpErrorResponse) => {
        const message =
          error.status === 409
            ? $localize`:@@mini-router.form.duplicate:Un mini-routeur utilise déjà cette MAC constructeur ou ce numéro.`
            : detailOf(
                error,
                $localize`:@@mini-router.form.error:Impossible d'enregistrer le mini-routeur.`,
              );
        this.notificationService.errorNotification(
          error.status,
          undefined,
          message,
        );
      },
    });
  }
}
